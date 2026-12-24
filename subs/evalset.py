"""Tập đánh giá A1: ghép câu FLEURS vi_vn test thành file dài, mốc thời gian thật + câu en cùng id.

Mốc gold = ranh giới clip trong file ghép (tính theo mẫu, chính xác). Clip FLEURS có chút lặng đầu/cuối
nên mốc là cận ngoài của lời nói, không phải mốc từ.
CLI: python -m subs.evalset  (cần cache, xem docs/DATA.md)
"""
import json
import os
import random
import struct
import sys
import tarfile
import urllib.request
import wave
from array import array
from pathlib import Path

SR = 16000
FLEURS_REV = "70bb2e84b976b7e960aa89f1c648e09c59f894dd"
URL = "https://huggingface.co/datasets/google/fleurs/resolve/%s/data/%s/%s"


def cache_dir() -> Path:
    return Path(os.environ.get("SUBS_CACHE", Path.home() / ".cache" / "vi-subtitle-studio")) / "fleurs"


def read_tsv(lines):
    """TSV FLEURS (id, file, raw, norm, chars, num_samples, gender) -> list dict, giữ raw_transcription."""
    rows = []
    for ln in lines:
        c = ln.rstrip("\r\n").split("\t")
        if len(c) == 1 and not c[0]:
            continue
        if len(c) < 7:
            raise ValueError(f"dòng TSV thiếu cột: {ln[:60]!r}")
        rows.append({"sent": c[0], "file": c[1], "text": c[2], "n": int(c[5])})
    return rows


def pick_clips(vi, en, seed=0):
    """Mỗi câu một clip (chọn ngẫu nhiên có seed trong các người đọc), chỉ câu có bản en. Trả list theo id câu."""
    en_text = {r["sent"]: r["text"] for r in en}
    by = {}
    for r in sorted(vi, key=lambda r: r["file"]):
        if r["sent"] in en_text:
            by.setdefault(r["sent"], []).append(r)
    rng = random.Random(seed)
    return [dict(rng.choice(by[s]), en=en_text[s]) for s in sorted(by)]


def plan(clips, n_files=20, dur_range=(60, 180), gap_range=(0.3, 1.0), seed=0):
    """Chia clip (đã xáo) thành file có độ dài đích ngẫu nhiên trong dur_range; khoảng lặng giữa các clip ngẫu nhiên.

    Trả list file: {"name", "cues": [{id, start, end, vi, en, file}], "gaps": [giây giữa clip i và i+1]}.
    Thời gian tính theo số mẫu nguyên nên cộng lại đúng từng mẫu. Hết clip thì dừng sớm.
    """
    rng = random.Random(seed)
    pool = list(clips)
    rng.shuffle(pool)
    out, i = [], 0
    for k in range(n_files):
        target, t, cues, gaps = rng.uniform(*dur_range), 0, [], []
        while i < len(pool) and t / SR < target:
            c = pool[i]
            if cues:
                g = round(rng.uniform(*gap_range) * SR)
                gaps.append(g)
                t += g
            cues.append({"id": c["sent"], "start": t / SR, "end": (t + c["n"]) / SR,
                         "vi": c["text"], "en": c["en"], "file": c["file"]})
            t += c["n"]
            i += 1
        if not cues:
            break
        out.append({"name": f"eval_{k:02d}", "cues": cues, "gaps": [g / SR for g in gaps]})
    return out


def read_pcm16(path):
    """wav 16 kHz mono (PCM16 hoặc float32, FLEURS là float32) -> bytes int16 little-endian."""
    b = Path(path).read_bytes()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError(f"không phải wav: {path}")
    pos, fmt = 12, None
    while pos + 8 <= len(b):
        cid, size = b[pos:pos + 4], struct.unpack_from("<I", b, pos + 4)[0]
        body = b[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", body)  # tag, ch, sr, byterate, align, bits
        elif cid == b"data":
            break
        pos += 8 + size + (size & 1)
    else:
        raise ValueError(f"thiếu chunk data: {path}")
    tag, ch, sr, _, _, bits = fmt
    assert (ch, sr) == (1, SR), (path, ch, sr)
    if (tag, bits) == (1, 16):
        return body
    if (tag, bits) == (3, 32):
        f = array("f")
        f.frombytes(body[:len(body) // 4 * 4])
        if sys.byteorder == "big":
            f.byteswap()
        o = array("h", (max(-32768, min(32767, round(x * 32768))) for x in f))
        if sys.byteorder == "big":
            o.byteswap()
        return o.tobytes()
    raise ValueError(f"định dạng wav chưa hỗ trợ {tag}/{bits}: {path}")


def write_wav(path, clip_paths, gaps):
    """Nối clip với khoảng lặng gaps (giây) thành wav 16 kHz mono 16-bit; trả tổng số mẫu."""
    total = 0
    with wave.open(str(path), "wb") as o:
        o.setnchannels(1), o.setsampwidth(2), o.setframerate(SR)
        for j, p in enumerate(clip_paths):
            pcm = read_pcm16(p)
            o.writeframes(pcm)
            total += len(pcm) // 2
            if j < len(gaps):
                n = round(gaps[j] * SR)
                o.writeframes(b"\0\0" * n)
                total += n
    return total


def _fetch(url, dest: Path):
    if dest.exists():
        return
    tmp = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(url) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.replace(dest)


def build(out_name="evalset"):
    d = cache_dir()
    d.mkdir(parents=True, exist_ok=True)
    _fetch(URL % (FLEURS_REV, "vi_vn", "test.tsv"), d / "vi_test.tsv")
    _fetch(URL % (FLEURS_REV, "en_us", "test.tsv"), d / "en_test.tsv")
    _fetch(URL % (FLEURS_REV, "vi_vn", "audio/test.tar.gz"), d / "vi_test.tar.gz")
    if not (d / "test").is_dir():
        root = d.resolve()
        with tarfile.open(d / "vi_test.tar.gz") as t:
            ms = [m for m in t if (d / m.name).resolve().is_relative_to(root)]  # chống path traversal
            t.extractall(d, members=ms)
    rd = lambda n: read_tsv((d / n).read_text(encoding="utf-8").splitlines())
    files = plan(pick_clips(rd("vi_test.tsv"), rd("en_test.tsv")))
    od = d.parent / out_name
    od.mkdir(exist_ok=True)
    with open(od / "manifest.jsonl", "w", encoding="utf-8", newline="\n") as mf:
        for f in files:
            n = write_wav(od / (f["name"] + ".wav"), [d / "test" / c["file"] for c in f["cues"]], f["gaps"])
            f["audio"], f["duration"] = f["name"] + ".wav", n / SR
            assert abs(f["cues"][-1]["end"] - f["duration"]) < 1e-9
            mf.write(json.dumps(f, ensure_ascii=False) + "\n")
    return od


if __name__ == "__main__":
    print(build())
