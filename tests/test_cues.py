from subs.cues import build_cues, timing_dev, violations, wrap
from subs.srt import Cue


def mk(text, t0=0.0, step=0.3):
    return [{"w": w, "start": t0 + i * step, "end": t0 + (i + 1) * step} for i, w in enumerate(text.split())]


def test_wrap_two_lines_and_weak_word_not_at_line_end():
    t = "tôi thích đọc sách vào buổi sáng và uống cà phê ở quán"
    out = wrap(t)
    assert all(len(l) <= 42 for l in out.split("\n")) and len(out.split("\n")) == 2
    assert not out.split("\n")[0].endswith(" và")
    assert wrap("ngắn") == "ngắn"


def test_build_cues_obey_rules_on_long_speech():
    ws = mk(" ".join(["xin chào các bạn hôm nay chúng ta học về trí tuệ nhân tạo"] * 8))
    cues = build_cues(ws)
    assert len(cues) > 1 and all(violations(c) == [] for c in cues)
    assert [w for c in cues for w in c.text.split()] == [w["w"] for w in ws]  # không mất/đổi từ
    assert all(a.end <= b.start for a, b in zip(cues, cues[1:]))


def test_pause_splits_cue_and_min_duration():
    ws = mk("một hai", 0) + mk("ba bốn", 3.0)
    cues = build_cues(ws)
    assert len(cues) == 2 and cues[1].start == 3.0
    assert all(c.end - c.start >= 1.0 for c in cues)


def test_no_split_before_weak_word_when_avoidable():
    ws = mk("a b c d e f g h", 0, 0.3)
    ws[4]["start"] += 1  # nghỉ dài trước "e" nhưng "d" đứng trước là từ yếu -> không ngắt ở đó
    ws[3]["w"] = "của"
    for i in range(5, 8):
        ws[i]["start"] += 1
    assert len(build_cues(ws)) == 1


def test_violations_detects_each_rule():
    assert violations(Cue(0, 0.5, "ab")) == ["min_dur"]
    assert "cps" in violations(Cue(0, 1, "x" * 30))
    assert "max_dur" in violations(Cue(0, 8, "ab"))
    assert "line_len" in violations(Cue(0, 7, "x" * 43))
    assert "lines" in violations(Cue(0, 7, "a\nb\nc"))


def test_timing_dev():
    gold = [{"start": 10.0, "end": 20.0}, {"start": 30, "end": 31}]
    cues = [Cue(11, 14, "a"), Cue(15, 19, "b")]
    assert timing_dev(gold, cues) == [(1.0, -1.0)]


def test_too_short_cue_squeezed_by_next_is_merged():
    ws = mk("một hai", 0, 0.1) + mk("ba bốn", 0.8, 0.1)  # cue đầu chỉ có 0,8 s trước cue kế < 1 s
    cues = build_cues(ws)
    assert len(cues) == 1 and cues[0].text == "một hai ba bốn" and violations(cues[0]) == []
