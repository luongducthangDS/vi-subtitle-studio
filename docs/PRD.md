# PRD: vi-subtitle-studio

## Vấn đề
Video ngắn tiếng Việt (bài giảng, review sản phẩm, truyền thông nội bộ) cần phụ đề tiếng Việt và tiếng Anh. Làm tay tốn nhiều lần thời lượng video; phụ đề tự động thường lệch thời gian, dòng quá dài, hiện quá nhanh để đọc.

## Cho ai
Người làm nội dung, giảng viên, phòng truyền thông. Người đọc portfolio: nhà tuyển dụng AI engineer mảng speech/video.

## Luồng tạo giá trị
Video ≤ 3 phút → tách audio (ffmpeg) → VAD + ASR có mốc thời gian → cắt cue theo luật đọc → người dùng sửa nhanh trên web (nghe lại đúng đoạn) → dịch sang tiếng Anh → xuất SRT/VTT + video xem trước có phụ đề.

## Mục tiêu
1. Pipeline ASR có timestamp chạy CPU (sherpa-onnx, model từ vi-asr-bench) và bộ cắt cue: ≤ 42 ký tự/dòng, ≤ 2 dòng, ≤ 17 ký tự/giây, 1–7 giây/cue, không cắt giữa cụm từ khi tránh được.
2. Tập đánh giá có gold timing và bản dịch tham chiếu: ghép câu FLEURS `vi_vn` thành file dài kèm mốc thời gian thật; FLEURS song song theo id câu nên có câu tiếng Anh tương ứng làm tham chiếu (kiểm license CC BY 4.0).
3. Số đo: WER; lệch thời gian bắt đầu/kết thúc cue (median, p90, ms); tỉ lệ cue vi phạm luật đọc; chrF/BLEU bản dịch với MT mở chạy CPU (kiểm license model), LLM tuỳ chọn.
4. **Sản phẩm dùng thử trên Render free**: tải video hoặc dùng video mẫu, xem phụ đề chạy theo video, sửa cue, xem bản dịch, tải SRT/VTT.

## Không làm
- Không tải video từ YouTube/nền tảng khác (điều khoản dịch vụ), chỉ nhận file người dùng tải lên.
- Không lồng tiếng bằng giọng người thật, không lưu video người dùng.

## Tiêu chí xong
Mục tiêu 1–4 có số tự chạy ra, test xanh, sản phẩm deploy-ready.
