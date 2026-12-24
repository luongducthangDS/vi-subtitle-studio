# Dữ liệu

## FLEURS vi_vn + en_us test (A1 tập đánh giá)
- Nguồn: https://huggingface.co/datasets/google/fleurs, revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd` (cùng revision với vi-asr-bench). Tải `data/vi_vn/test.tsv`, `data/vi_vn/audio/test.tar.gz`, `data/en_us/test.tsv`.
- License: CC-BY-4.0 (theo thẻ dataset trên HF; Conneau et al. 2022). Audio để ngoài repo (`SUBS_CACHE`); manifest `data/evalset_manifest.jsonl` (83 KB, chứa câu vi/en gốc) commit kèm ghi nguồn này.
- SHA-256 của tar vi: `b359261216ef14b8eea159abce794e270c2a0be903218cf1e1e8f7c7c1565b5c` (khớp ghi chép ở vi-asr-bench). WAV FLEURS là float32 16 kHz mono; `subs/evalset.py` đổi sang int16.
- Dựng: `SUBS_CACHE=<cache> python -m subs.evalset` (seed 0). Mỗi câu một clip (chọn ngẫu nhiên có seed trong các người đọc; cả 347 câu vi test đều có câu en cùng id), xáo, ghép thành file đích 60–180 s, khoảng lặng số 0 giữa clip 0,3–1,0 s.
- Kết quả đo (tự chạy): 20 file, tổng 2490 s, mỗi file 71,5–182,6 s (median 128,7; file dài nhất hơi quá 3 phút), 187 cue (6–14/file), 187 id câu khác nhau. Kiểm: khoảng giữa clip toàn mẫu 0, mọi clip có tín hiệu, độ dài wav khớp mốc cuối.
- Gold: `start/end` mỗi cue = ranh giới clip trong file ghép (chính xác theo mẫu). Clip FLEURS có chút lặng đầu/cuối nên gold là cận ngoài của lời nói, không phải mốc từ; lệch đo ở A3 có sai số nền cỡ đó (chưa đo).
- Hạn chế: mỗi cue gold là cả câu FLEURS (thường 8–20 s), dài hơn cue phụ đề thật (≤ 7 s). Gold dùng để đo lệch bắt đầu/kết thúc của câu và WER, chưa phải gold cho luật cắt cue.

## Model A2 (ASR + VAD)
- ASR: `hynt/Zipformer-30M-RNNT-6000h`, revision `ad6f873b5f5b6ed083821253a88d81afed2505c4`, bản int8, qua sherpa-onnx 2.0.4 (pip), greedy search. License **CC-BY-NC-ND-4.0** (theo thẻ HF): chỉ phi thương mại, không sửa đổi model; giao diện demo phải ghi rõ. Model để ngoài repo (`SUBS_CACHE/models/zipformer30m`), `subs.asr.download` tải đúng revision.
- VAD: `silero_vad.onnx` từ release `asr-models` của k2-fsa/sherpa-onnx (file onnx, không phải exe), SHA-256 `9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6`; license MIT (silero-vad, chưa kiểm lại trong phiên này, unverified). Đoạn VAD tối đa 20 s.
- Đo (tự chạy, `python -m subs.asr`, CPU 4 luồng, 20 file A1, 2490 s): **WER corpus 14,5 %** (0,1454; chuẩn hoá: NFC, chữ thường, bỏ dấu câu; ref = ghép câu gold vi), RTF 0,09–0,11. Ở vi-asr-bench cùng model đạt 9,1 % trên FLEURS test từng câu; chênh có thể do VAD cắt/bỏ sót hoặc số đọc thành chữ so với ref viết số, **chưa tách nguyên nhân**.
- Timestamp từ = thời điểm bắt đầu token BPE đầu từ. Đo sơ (185 cue có từ rơi trong ±1 s quanh cue gold, chưa phải số A3 chính thức): từ đầu muộn hơn gold start median 1,15 s, từ cuối kết thúc sớm hơn gold end median 1,06 s — khớp với lặng đầu/cuối clip FLEURS đã nêu ở trên, nên gold là cận ngoài.

## Đo A3 (cắt cue)
- `SUBS_CACHE=<cache> python -m subs.cues`, đầu vào là từ ASR của A2 trên 20 file A1. Tham số lấy thẳng từ PRD (42 ký tự, 2 dòng, 17 cps, 1–7 s); `PAUSE`=0,7 s, `TAIL`=0,6 s và danh sách từ yếu đặt trước theo kinh nghiệm, **không tune** (A1 chưa chia dev/test nên không dùng làm tập chọn tham số).
- Kết quả (tự chạy): 596 cue (median 2,88 s) cho 187 câu gold. **Vi phạm luật: 55/596 = 9,2 %** (cps 51, line_len 3, min_dur 1, max_dur 1, lines 0). Lần chạy đầu chưa gộp cue: 17,9 %.
- Lệch thời gian (cue đầu/cuối có điểm giữa trong câu gold; 184/187 câu khớp): bắt đầu |lệch| median 1248 ms, p90 2405 ms (có dấu median +1174 ms, cue muộn); kết thúc |lệch| median 1038 ms, p90 2032 ms (có dấu −991 ms, cue sớm). Phần lớn là lặng đầu/cuối clip FLEURS (gold là cận ngoài, xem A2), nên đây là cận trên của lệch thật, chưa tách riêng sai số cắt cue.
- Hạn chế: ASR ra chữ HOA không dấu câu; `line_len` 3 cue do không có điểm tách hai dòng cân đối.
