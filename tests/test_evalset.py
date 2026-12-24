import wave

import struct

from subs.evalset import SR, pick_clips, plan, read_pcm16, read_tsv, write_wav


def _tsv(sent, f, n):
    return f"{sent}\t{f}\tText {f}\tnorm\tchars\t{n}\tMALE"


def test_pick_one_per_sentence_and_needs_en():
    vi = read_tsv([_tsv("1", "a.wav", 100), _tsv("1", "b.wav", 200), _tsv("2", "c.wav", 50), _tsv("3", "d.wav", 9)])
    en = read_tsv([_tsv("1", "x.wav", 1), _tsv("2", "y.wav", 1)])
    cl = pick_clips(vi, en)
    assert [c["sent"] for c in cl] == ["1", "2"]  # câu 3 không có en
    assert pick_clips(vi, en) == cl  # seed cố định


def _clips(k):
    return [{"sent": str(i), "file": f"{i}.wav", "text": f"vi{i}", "en": f"en{i}", "n": SR * 10} for i in range(k)]


def test_plan_timing_exact_and_deterministic():
    fs = plan(_clips(60), n_files=3, dur_range=(30, 40))
    assert fs == plan(_clips(60), n_files=3, dur_range=(30, 40))
    assert len(fs) == 3
    for f in fs:
        cs = f["cues"]
        assert cs[0]["start"] == 0
        for a, b, g in zip(cs, cs[1:], f["gaps"]):
            assert 0.3 <= g <= 1.0 and abs(b["start"] - a["end"] - g) < 1e-9
            assert abs(a["end"] - a["start"] - 10) < 1e-9


def test_plan_stops_when_clips_run_out():
    assert len(plan(_clips(5), n_files=20, dur_range=(30, 40))) < 20


def test_write_wav_length(tmp_path):
    ps = []
    for i, n in enumerate((1600, 800)):
        p = tmp_path / f"{i}.wav"
        with wave.open(str(p), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
            w.writeframes(b"\1\0" * n)
        ps.append(p)
    out = tmp_path / "o.wav"
    assert write_wav(out, ps, [0.5]) == 1600 + 8000 + 800
    with wave.open(str(out)) as w:
        assert w.getnframes() == 10400


def _float_wav(path, xs):
    d = struct.pack(f"<{len(xs)}f", *xs)
    fmt = struct.pack("<HHIIHHH", 3, 1, SR, SR * 4, 4, 32, 0)
    path.write_bytes(b"RIFF" + struct.pack("<I", 4 + 8 + 18 + 8 + 12 + 8 + len(d)) + b"WAVE"
                     + b"fmt " + struct.pack("<I", 18) + fmt
                     + b"fact" + struct.pack("<II", 4, len(xs)) + b"data" + struct.pack("<I", len(d)) + d)


def test_read_float32_wav(tmp_path):
    p = tmp_path / "f.wav"
    _float_wav(p, [0.0, 0.5, -0.5, 2.0])  # 2.0 phải bị cắt về max
    assert struct.unpack("<4h", read_pcm16(p)) == (0, 16384, -16384, 32767)
