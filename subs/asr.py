"""A2 ASR có timestamp: silero VAD + Zipformer-30M (sherpa-onnx), timestamp từ theo token BPE.

Lõi thuần (words_from_tokens, wer) test bằng pytest; sherpa-onnx import lazy.
CLI: SUBS_CACHE=<cache> python -m subs.asr  -> <cache>/asr/eval_XX.json + in WER
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

SR = 16000
ZIP_ID, ZIP_REV = "hynt/Zipformer-30M-RNNT-6000h", "ad6f873b5f5b6ed083821253a88d81afed2505c4"
ZIP_FILES = ["bpe.model", "config.json", "encoder-epoch-20-avg-10.int8.onnx",
             "decoder-epoch-20-avg-10.int8.onnx", "joiner-epoch-20-avg-10.int8.onnx"]
VAD_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx"
MAX_SEG = 20.0  # giây; VAD cắt tiếp nếu câu liền không nghỉ


def cache() -> Path:
    return Path(os.environ.get("SUBS_CACHE", Path.home() / ".cache" / "vi-subtitle-studio"))


def download(dest: Path):
    d = dest / "models" / "zipformer30m"
    d.mkdir(parents=True, exist_ok=True)
    for f in ZIP_FILES:
        if not (d / f).exists():
            urllib.request.urlretrieve(f"https://huggingface.co/{ZIP_ID}/resolve/{ZIP_REV}/{f}", d / f)
    v = dest / "models" / "silero_vad.onnx"
    if not v.exists():
        urllib.request.urlretrieve(VAD_URL, v)
    return d, v


def words_from_tokens(tokens, times, offset=0.0):
    """Token BPE (tiền tố khoảng trắng hoặc "▁" mở từ mới; sherpa-onnx trả khoảng trắng) + thời điểm bắt đầu token -> [{w, start, end}].
    end của từ = start của từ kế; từ cuối kéo thêm 0,2 s (không biết kết thúc thật)."""
    words = []
    for t, ts in zip(tokens, times):
        if t[:1] in (" ", "▁") or not words:
            words.append({"w": t.lstrip(" ▁"), "start": offset + ts, "end": offset + ts})
        else:
            words[-1]["w"] += t
    for a, b in zip(words, words[1:]):
        a["end"] = b["start"]
    if words:
        words[-1]["end"] += 0.2
    return [w for w in words if w["w"]]


def normalize(text):
    t = unicodedata.normalize("NFC", text).lower()
    t = "".join(" " if unicodedata.category(c)[0] in "PS" else c for c in t)
    return t.split()


def _edits(r, h):
    prev = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        cur = [i]
        for j, b in enumerate(h, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b)))
        prev = cur
    return prev[-1]


def wer(pairs):
    """Corpus WER: tổng lỗi / tổng từ ref sau normalize. pairs: [(ref, hyp)]."""
    e = n = 0
    for ref, hyp in pairs:
        r = normalize(ref)
        e += _edits(r, normalize(hyp))
        n += len(r)
    return e / n


def load_wav(path):
    import wave
    import numpy as np
    with wave.open(str(path)) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype("float32") / 32768


class Asr:
    def __init__(self, root: Path, threads=4):
        import sherpa_onnx
        self.sh = sherpa_onnx
        d, self.vad_path = download(root)
        e = "epoch-20-avg-10.int8.onnx"
        self.rec = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=str(d / f"encoder-{e}"), decoder=str(d / f"decoder-{e}"), joiner=str(d / f"joiner-{e}"),
            tokens=str(d / "config.json"), num_threads=threads, sample_rate=SR, feature_dim=80,
            decoding_method="greedy_search", modeling_unit="bpe", bpe_vocab=str(d / "bpe.model"))

    def segments(self, x):
        """VAD -> [(start_sample, samples)]; mặc định silero, ngưỡng mặc định sherpa, max 20 s."""
        c = self.sh.VadModelConfig()
        c.silero_vad.model = str(self.vad_path)
        c.silero_vad.max_speech_duration = MAX_SEG
        c.sample_rate = SR
        vad = self.sh.VoiceActivityDetector(c, buffer_size_in_seconds=60)
        win, out = c.silero_vad.window_size, []
        for i in range(0, len(x) - win + 1, win):
            vad.accept_waveform(x[i:i + win])
            while not vad.empty():
                out.append((vad.front.start, vad.front.samples))
                vad.pop()
        vad.flush()
        while not vad.empty():
            out.append((vad.front.start, vad.front.samples))
            vad.pop()
        return out

    def transcribe(self, x):
        """float32 wav -> {"text", "words"}; mỗi đoạn VAD giải mã riêng, thời gian cộng offset đoạn."""
        words = []
        for start, seg in self.segments(x):
            s = self.rec.create_stream()
            s.accept_waveform(SR, seg)
            self.rec.decode_stream(s)
            r = s.result
            words += words_from_tokens(list(r.tokens), list(r.timestamps), start / SR)
        return {"text": " ".join(w["w"] for w in words), "words": words}


def main():
    import time
    root = cache()
    man = [json.loads(l) for l in (Path(__file__).parent.parent / "data" / "evalset_manifest.jsonl").open(encoding="utf-8")]
    out = root / "asr"
    out.mkdir(exist_ok=True)
    asr, pairs, dur, t0 = Asr(root), [], 0.0, time.time()
    for f in man:
        x = load_wav(root / "evalset" / f"{f['name']}.wav")
        dur += len(x) / SR
        r = asr.transcribe(x)
        (out / f"{f['name']}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        pairs.append((" ".join(c["vi"] for c in f["cues"]), r["text"]))
        print(f["name"], f"WER {wer(pairs[-1:]):.3f}", flush=True)
    print(f"WER corpus {wer(pairs):.4f} files={len(pairs)} audio={dur:.0f}s RTF={(time.time()-t0)/dur:.3f}")


if __name__ == "__main__":
    main()
