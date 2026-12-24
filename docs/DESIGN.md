# Thiết kế

## Sản phẩm web
- FastAPI phục vụ API + một trang HTML/JS thuần (không framework build). Giao diện tiếng Việt, dùng được ở 390 px và 1440 px, bàn phím đi được hết luồng chính.
- Có nút "Dùng mẫu" chạy ngay với dữ liệu mẫu đi kèm repo (nhỏ, license mở) để người lạ thử trong 10 giây.
- Hiện rõ: model nào đang chạy, thời gian xử lý, giới hạn (độ dài/dung lượng tối đa), phần nào là "kết quả chạy sẵn" khi máy free không đủ sức chạy thật.
- Trang "Đánh giá" hiển thị bảng số đo trong `reports/` và giới hạn của chúng.
- Màu: nền trắng, chữ #1f2937, nhấn #1F4E79, cảnh báo #b45309, lỗi #b91c1c. Font hệ thống. Không animation thừa.

## Đầu ra máy đọc
- Kết quả đánh giá: `reports/*.json` (máy đọc) + `reports/*.md` (bảng). Số in 1–3 chữ số thập phân, có n và CI 95 % khi là tỉ lệ.
- API trả JSON; lỗi trả `{"error": "...", "detail": "..."}` với mã HTTP đúng.
