"""Cue phụ đề: định dạng SRT và chia cue dài."""
from dataclasses import dataclass


@dataclass
class Cue:
    start: float  # giây
    end: float
    text: str


def ts(sec: float) -> str:
    ms = round(sec * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(cues: list[Cue]) -> str:
    return "\n".join(f"{i}\n{ts(c.start)} --> {ts(c.end)}\n{c.text}\n" for i, c in enumerate(cues, 1))


def split_long(cue: Cue, max_chars: int = 84) -> list[Cue]:
    """Chia theo từ thành các cue ≤ max_chars; thời gian chia theo tỉ lệ số ký tự (chưa có timestamp từng từ)."""
    words, parts, cur = cue.text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            parts.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        parts.append(cur)
    total, out, t = sum(len(p) for p in parts), [], cue.start
    for p in parts:
        dur = (cue.end - cue.start) * len(p) / total
        out.append(Cue(round(t, 3), round(t + dur, 3), p))
        t += dur
    out[-1].end = cue.end
    return out
