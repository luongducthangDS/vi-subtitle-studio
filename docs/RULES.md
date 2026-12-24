# Quy tắc

- Không ghi con số nào chưa tự chạy ra. Số tác giả model tự báo phải ghi nhãn "tự báo" kèm nguồn.
- Mỗi dataset và model ghi nguồn, license, revision trong `docs/DATA.md` trước khi dùng. License không cho phân phối lại thì không commit file; license phi thương mại thì ghi rõ trên giao diện demo.
- Âm thanh, video, ảnh, model, cache để ngoài repo (biến môi trường `SUBS_CACHE`, mặc định `~/.cache/vi-subtitle-studio`). Không commit file > 1 MB.
- Chỉ dùng runtime cài bằng pip (onnxruntime, sherpa-onnx, ...). Không chạy file exe tải về (auto mode chặn). ffmpeg lấy qua gói pip (`imageio-ffmpeg`) hoặc apt trong Docker.
- Không dùng API trả tiền, không tạo tài khoản, không đọc `.env`. LLM/VLM chỉ là tuỳ chọn qua biến môi trường của nền tảng; thiếu khoá thì sản phẩm vẫn chạy đủ luồng chính bằng model mở hoặc luật.
- Không lưu dữ liệu người dùng tải lên; xử lý xong xoá file tạm.
- Không dùng giọng, ảnh, dữ liệu của người thật khi chưa có license cho phép. Không clone giọng người thật.
- Seed cố định cho mọi phép ngẫu nhiên. Tập test không dùng để chọn ngưỡng/tham số (chọn trên dev).
- Logic mới phải có test. Không xoá hay nới test có sẵn để cho xanh.
- Demo public: FastAPI + HTML/JS thuần, không Streamlit.
