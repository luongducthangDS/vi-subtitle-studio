# Tasks

- [x] Cue, định dạng SRT, chia cue dài theo số ký tự với thời gian chia theo tỉ lệ độ dài (`subs/srt.py`, test).
- [x] **A1 Tập đánh giá** ghép câu FLEURS vi_vn test thành ~20 file 1–3 phút (khoảng lặng 0,3–1 s), ghi mốc thời gian thật từng câu và câu tiếng Anh cùng id. Audio vào cache; repo có script + manifest. `docs/DATA.md`.
- [x] **A2 ASR có timestamp** sherpa-onnx (timestamp token/từ), VAD; WER trên A1.
- [ ] **A3 Cắt cue** theo luật đọc trong PRD; đo lệch thời gian cue so với gold (median, p90) và tỉ lệ vi phạm luật; test luật trên ví dụ tự tạo.
- [ ] **T1 Dịch** MT mở chạy CPU (kiểm license, RAM); chrF/BLEU so tham chiếu FLEURS en; LLM tuỳ chọn qua biến môi trường.
- [ ] **M1 Media** video → wav (ffmpeg qua imageio-ffmpeg), xuất VTT, burn-in bản xem trước ngắn; test với video tổng hợp vài giây tự sinh.
- [ ] **S1 Sản phẩm: API** `app/main.py` FastAPI: endpoint xử lý chính (giới hạn dung lượng/độ dài, kiểm định dạng bằng nội dung file chứ không bằng đuôi), `/healthz`, `/api/samples`. Không lưu file người dùng. Test bằng TestClient với dữ liệu tự sinh.
- [ ] **S2 Sản phẩm: giao diện** trang HTML/JS theo `docs/DESIGN.md`: trình phát video + danh sách cue sửa được (nhấn cue thì tua tới đó), nút "Dùng mẫu", trang Đánh giá, ghi license model. Mở bằng Playwright ở 390 px và 1440 px, xem console sạch, chụp ảnh vào `docs/img/`.
- [ ] **S3 Sản phẩm: deploy-ready** `Dockerfile` đọc `$PORT`, model tải lúc build (revision ghim). Đích: Render free (512 MB RAM, 0,1 CPU, ngủ sau 15 phút). Đo RAM đỉnh bằng `docker run --memory=512m` và thời gian xử lý dữ liệu mẫu, ghi vào README. Phần không vừa 512 MB/0,1 CPU thì dùng kết quả chạy sẵn cho dữ liệu mẫu, ghi rõ trên giao diện. README: link demo ở đầu (`TODO: link` tới khi deploy), ảnh chụp, không hướng dẫn người dùng cuối chạy local. Deploy thật do phiên ban ngày làm (user đã cho phép), không phải bộ chạy đêm.
- [ ] **F1 README**: luồng, bảng số đo, giới hạn.
