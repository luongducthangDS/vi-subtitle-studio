# vi-subtitle-studio: agent notes

Video tiếng Việt → phụ đề + bản dịch: ffmpeg, VAD + ASR có timestamp (sherpa-onnx), cắt cue theo luật đọc, dịch vi→en bằng MT mở, trình soạn web, xuất SRT/VTT. Đo WER, lệch thời gian cue, vi phạm luật đọc, chrF bản dịch.

Đọc trước: [docs/RULES.md](docs/RULES.md) > [docs/PRD.md](docs/PRD.md) > [ARCHITECTURE](docs/ARCHITECTURE.md), [DESIGN](docs/DESIGN.md), [TASKS](docs/TASKS.md), [PROGRESS](docs/PROGRESS.md).

## Trạng thái (2026-12-24)
- A1 xong: tập đánh giá 20 file (manifest trong `data/`, audio dựng bằng `python -m subs.evalset` vào `SUBS_CACHE`). Chưa có model hay số đo chất lượng.
- Việc tiếp: mục đầu tiên chưa tick trong `docs/TASKS.md`.

## Gotchas
- Dùng `.venv/Scripts/python.exe`; `python` trên PATH là venv của fraud-graph.
- Dữ liệu/model tải về để ngoài repo qua biến `SUBS_CACHE` (bộ chạy đêm đặt bằng thư mục cache trong prompt). Thư viện nặng (onnxruntime, sherpa-onnx...) có thể cài vào venv trong cache, import kiểu lazy để test lõi chỉ cần pytest.
- Auto mode hay chặn chạy file exe tải về; chỉ dùng runtime cài bằng pip.
- Model ASR tiếng Việt đã đo sẵn ở repo anh em `../vi-asr-bench` (Zipformer-30M, Gipformer-68M, viet-asr qua sherpa-onnx; PhoWhisper gated). Đọc code ở đó để dùng lại, không copy số đo.
