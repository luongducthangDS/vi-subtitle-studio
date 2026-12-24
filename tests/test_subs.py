from subs.srt import Cue, split_long, to_srt, ts


def test_timestamp_format():
    assert ts(0) == "00:00:00,000"
    assert ts(3661.5) == "01:01:01,500"
    assert ts(59.9996) == "00:01:00,000"


def test_srt_numbering_and_layout():
    s = to_srt([Cue(0, 1.2, "Xin chào"), Cue(1.5, 3, "các bạn")])
    assert s.startswith("1\n00:00:00,000 --> 00:00:01,200\nXin chào\n")
    assert "\n2\n00:00:01,500 --> 00:00:03,000\ncác bạn\n" in s


def test_split_keeps_words_and_bounds():
    text = "hôm nay chúng ta sẽ tìm hiểu cách nhận dạng giọng nói tiếng Việt trên máy tính cá nhân"
    parts = split_long(Cue(10, 20, text), max_chars=30)
    assert " ".join(p.text for p in parts) == text
    assert all(len(p.text) <= 30 for p in parts)
    assert parts[0].start == 10 and parts[-1].end == 20
    assert all(a.end <= b.start + 1e-6 for a, b in zip(parts, parts[1:]))


def test_short_cue_unchanged():
    c = Cue(1, 2, "ngắn")
    assert split_long(c) == [c]
