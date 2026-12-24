"""A3 Cắt cue theo luật đọc (PRD): ≤42 ký tự/dòng, ≤2 dòng, ≤17 ký tự/giây, 1–7 s/cue, tránh cắt giữa cụm từ.

Đầu vào: từ có timestamp [{w,start,end}] của subs.asr. Lõi thuần, không phụ thuộc model.
CLI: SUBS_CACHE=<cache> python -m subs.cues  -> <cache>/cues/eval_XX.json + in số đo
"""
import json
import statistics
from pathlib import Path

from subs.srt import Cue

MAX_LINE, MAX_LINES, MAX_CPS, MIN_DUR, MAX_DUR = 42, 2, 17.0, 1.0, 7.0
PAUSE = 0.7  # giây; khoảng start-start giữa hai từ ≥ ngưỡng thì ưu tiên ngắt cue (chọn trước theo kinh nghiệm, không tune)
TAIL = 0.6  # giây; từ cuối cue kéo dài tối đa chừng này (end của từ cuối ASR chỉ là mốc từ kế)
# Từ yếu: không nên đứng cuối dòng/cue (giới từ, liên từ, định từ tiếng Việt). Danh sách ngắn, viết tay.
WEAK = set("và của là các những một để với trong cho từ bởi như nhưng mà hoặc thì được bị có này đó khi nếu vì do tại về theo".split())


def _text(ws):
    return " ".join(w["w"] for w in ws)


def _cost(ws, i):
    """Chi phí ngắt cue giữa ws[i-1] và ws[i]. Từ chỉ có mốc bắt đầu (end = start từ kế) nên "nghỉ" = khoảng cách start-start."""
    gap = ws[i]["start"] - ws[i - 1]["start"]
    return (0.0 if gap >= PAUSE else 1.0) + (2.0 if ws[i - 1]["w"].lower() in WEAK else 0.0) - min(gap, 2.0) * 0.1


def wrap(text, max_line=MAX_LINE):
    """Một dòng nếu vừa; không thì tách hai dòng cân nhất, mỗi dòng ≤ max_line, không để từ yếu cuối dòng nếu tránh được."""
    if len(text) <= max_line:
        return text
    w = text.split()
    best = None
    for i in range(1, len(w)):
        a, b = " ".join(w[:i]), " ".join(w[i:])
        if len(a) > max_line or len(b) > max_line:
            continue
        k = (w[i - 1].lower() in WEAK, abs(len(a) - len(b)))
        if best is None or k < best[0]:
            best = (k, a, b)
    return f"{best[1]}\n{best[2]}" if best else text


def build_cues(words, max_line=MAX_LINE, max_lines=MAX_LINES, max_cps=MAX_CPS, min_dur=MIN_DUR, max_dur=MAX_DUR):
    """Từ có timestamp -> list[Cue]. Cue đầy (ký tự/thời lượng) thì lùi về điểm ngắt rẻ nhất ở nửa sau cue."""
    cap = max_line * max_lines
    groups, cur = [], []
    for w in words:
        trial = cur + [w]
        if cur and (len(_text(trial)) > cap or w["start"] - cur[0]["start"] > max_dur - 0.3):
            # chọn điểm ngắt trong nửa sau của cur (không ngắt sớm quá để cue không quá ngắn)
            lo = max(1, len(cur) // 2)
            k = min(range(lo, len(cur) + 1), key=lambda i: (_cost(trial, i), -i))
            groups.append(cur[:k])
            cur = cur[k:] + [w]
        elif cur and w["start"] - cur[-1]["start"] >= PAUSE and cur[-1]["w"].lower() not in WEAK:
            groups.append(cur)
            cur = [w]
        else:
            cur = trial
    if cur:
        groups.append(cur)
    def mk(g):
        s = g[0]["start"]
        e = min(g[-1]["end"], g[-1]["start"] + TAIL)
        return Cue(round(s, 3), round(max(e, s + min_dur, s + len(_text(g)) / max_cps), 3), wrap(_text(g), max_line))

    def bad(g, nxt):  # cue g (có thể bị cue kế chặn) vi phạm cps/min_dur?
        c = mk(g)
        if nxt and c.end > nxt[0]["start"]:
            c.end = nxt[0]["start"]
        return bool({"cps", "min_dur"} & set(violations(c, max_line, max_lines, max_cps, min_dur, max_dur)))

    def fits(g):
        return not violations(mk(g), max_line, max_lines, max_cps, min_dur, max_dur)

    i = 0  # gộp cue không đủ chỗ đọc vào cue kế (hoặc cue trước) nếu cue gộp hợp lệ
    while i < len(groups):
        nxt = groups[i + 1] if i + 1 < len(groups) else None
        if bad(groups[i], nxt):
            if nxt and fits(groups[i] + nxt):
                groups[i:i + 2] = [groups[i] + nxt]
                continue
            if i and fits(groups[i - 1] + groups[i]):
                groups[i - 1:i + 1] = [groups[i - 1] + groups[i]]
                i -= 1
                continue
        i += 1
    cues = [mk(g) for g in groups]
    for a, b in zip(cues, cues[1:]):  # không chồng cue kế
        if a.end > b.start:
            a.end = b.start
    return cues


def violations(cue, max_line=MAX_LINE, max_lines=MAX_LINES, max_cps=MAX_CPS, min_dur=MIN_DUR, max_dur=MAX_DUR):
    """Danh sách luật cue vi phạm (rỗng = ổn). Độc lập với build_cues."""
    lines, dur, v = cue.text.split("\n"), cue.end - cue.start, []
    if len(lines) > max_lines:
        v.append("lines")
    if any(len(l) > max_line for l in lines):
        v.append("line_len")
    if len(cue.text.replace("\n", " ")) / max(dur, 1e-9) > max_cps + 1e-6:
        v.append("cps")
    if dur < min_dur - 1e-6:
        v.append("min_dur")
    if dur > max_dur + 1e-6:
        v.append("max_dur")
    return v


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(p / 100 * (len(xs) - 1)))]


def timing_dev(gold, cues):
    """Mỗi câu gold: cue đầu / cuối có điểm giữa nằm trong [start,end] -> (start_cue - start_gold, end_cue - end_gold). Bỏ câu không có cue."""
    out = []
    for g in gold:
        inside = [c for c in cues if g["start"] <= (c.start + c.end) / 2 <= g["end"]]
        if inside:
            out.append((inside[0].start - g["start"], inside[-1].end - g["end"]))
    return out


def main():
    from subs.asr import cache
    root = cache()
    man = [json.loads(l) for l in (Path(__file__).parent.parent / "data" / "evalset_manifest.jsonl").open(encoding="utf-8")]
    out = root / "cues"
    out.mkdir(exist_ok=True)
    allc, dev, ngold = [], [], 0
    for f in man:
        words = json.loads((root / "asr" / f"{f['name']}.json").read_text(encoding="utf-8"))["words"]
        cues = build_cues(words)
        (out / f"{f['name']}.json").write_text(json.dumps([c.__dict__ for c in cues], ensure_ascii=False), encoding="utf-8")
        allc += cues
        dev += timing_dev(f["cues"], cues)
        ngold += len(f["cues"])
    bad = [violations(c) for c in allc]
    print(f"cue={len(allc)} gold={ngold} matched={len(dev)}")
    print(f"vi phạm: {sum(1 for b in bad if b)}/{len(bad)} = {sum(1 for b in bad if b) / len(bad):.4f}")
    for r in ("lines", "line_len", "cps", "min_dur", "max_dur"):
        print(f"  {r}: {sum(r in b for b in bad)}")
    for name, i in (("start", 0), ("end", 1)):
        a = [d[i] for d in dev]
        ab = [abs(x) for x in a]
        print(f"{name}: |dev| median {statistics.median(ab) * 1000:.0f} ms p90 {pct(ab, 90) * 1000:.0f} ms; signed median {statistics.median(a) * 1000:+.0f} ms")
    print(f"độ dài cue: median {statistics.median(c.end - c.start for c in allc):.2f}s")


if __name__ == "__main__":
    main()
