# Progress

## Xong
- 2026-12-24: dựng repo, 6 docs, `subs/srt.py` định dạng thời gian SRT, xuất SRT, chia cue dài theo số ký tự (thời gian chia theo tỉ lệ); 4 test.
- 2026-12-24: A1 tập đánh giá: `subs/evalset.py` + `data/evalset_manifest.jsonl` (20 file, 2490 s, 187 cue gold vi+en), chi tiết `docs/DATA.md`; 9 test.
- 2026-12-24: A2 `subs/asr.py`: silero VAD + Zipformer-30M (sherpa-onnx) + timestamp từ; WER 14,5 % trên 20 file A1 (chi tiết `docs/DATA.md`); 12 test.

- 2026-12-24: A3 `subs/cues.py` (`python -m subs.cues`): cắt cue từ từ có timestamp theo luật đọc + gộp cue quá ngắn/nhanh bị cue kế chặn; `violations()` đo độc lập; 19 test. Số đo trong `docs/DATA.md` mục A3.

## Lỗi / còn hở
- A3: 9,2 % cue vẫn vi phạm (chủ yếu cps > 17: tiếng nói nhanh, không kéo dài được vì cue kế sát). Lệch thời gian ~1 s bị chi phối bởi lặng đầu/cuối clip FLEURS (gold là cận ngoài), nên chưa phản ánh chất lượng cắt.
- WER 14,5 % cao hơn 9,1 % của vi-asr-bench cùng model; chưa tách nguyên nhân (VAD hay số/chữ).
- Chưa có số lệch cue chính thức (A3) và chrF (T1).

## Bước tiếp
- T1 (dịch). Mục đầu tiên chưa tick trong TASKS.md.
