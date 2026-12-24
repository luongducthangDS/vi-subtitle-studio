# Dữ liệu

## FLEURS vi_vn + en_us test (A1 tập đánh giá)
- Nguồn: https://huggingface.co/datasets/google/fleurs, revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd` (cùng revision với vi-asr-bench). Tải `data/vi_vn/test.tsv`, `data/vi_vn/audio/test.tar.gz`, `data/en_us/test.tsv`.
- License: CC-BY-4.0 (theo thẻ dataset trên HF; Conneau et al. 2022). Audio để ngoài repo (`SUBS_CACHE`); manifest `data/evalset_manifest.jsonl` (83 KB, chứa câu vi/en gốc) commit kèm ghi nguồn này.
- SHA-256 của tar vi: `b359261216ef14b8eea159abce794e270c2a0be903218cf1e1e8f7c7c1565b5c` (khớp ghi chép ở vi-asr-bench). WAV FLEURS là float32 16 kHz mono; `subs/evalset.py` đổi sang int16.
- Dựng: `SUBS_CACHE=<cache> python -m subs.evalset` (seed 0). Mỗi câu một clip (chọn ngẫu nhiên có seed trong các người đọc; cả 347 câu vi test đều có câu en cùng id), xáo, ghép thành file đích 60–180 s, khoảng lặng số 0 giữa clip 0,3–1,0 s.
- Kết quả đo (tự chạy): 20 file, tổng 2490 s, mỗi file 71,5–182,6 s (median 128,7; file dài nhất hơi quá 3 phút), 187 cue (6–14/file), 187 id câu khác nhau. Kiểm: khoảng giữa clip toàn mẫu 0, mọi clip có tín hiệu, độ dài wav khớp mốc cuối.
- Gold: `start/end` mỗi cue = ranh giới clip trong file ghép (chính xác theo mẫu). Clip FLEURS có chút lặng đầu/cuối nên gold là cận ngoài của lời nói, không phải mốc từ; lệch đo ở A3 có sai số nền cỡ đó (chưa đo).
- Hạn chế: mỗi cue gold là cả câu FLEURS (thường 8–20 s), dài hơn cue phụ đề thật (≤ 7 s). Gold dùng để đo lệch bắt đầu/kết thúc của câu và WER, chưa phải gold cho luật cắt cue.
