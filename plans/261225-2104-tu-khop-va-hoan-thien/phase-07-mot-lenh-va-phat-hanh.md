# Bước 7. Một lệnh, vòng tự sửa, phát hành

**Kết quả.** `python props/make.py --image <ảnh>` hoặc `--text "<mô tả>"` đi hết từ đầu vào tới scene Godot.

## Luồng

1. Agent đọc ảnh trực tiếp, viết tóm tắt: phải giữ, bị khuất, tự thiết kế. Không đi qua bộ nhận dạng cũ.
2. Tạo bản vẽ, kiểm bằng `sheet.py`.
3. Viết danh sách kiểm và số liệu loài, giáp hoặc người từ khuôn gần nhất.
4. Khớp hình, hoàn thiện, gắn xương, hoạt ảnh.
5. Máy đo, người duyệt riêng, phiếu lỗi. Sửa tối đa 4 lượt. Mỗi lượt sửa tối đa 3 phiếu, giữ bản tốt nhất, quay lại khi có phép đo tệ đi.
6. Xuất scene, công thức, bản vẽ, báo cáo.

## Việc làm

- [ ] `props/make.py` với bộ nhớ đệm từng bước và giới hạn thời gian. Lỗi mã chạy vòng riêng, không tính vào lượt sửa hình.
- [ ] Nói rõ khi không làm được. Không trả món gần giống mà báo thành công.
- [ ] Sau mỗi model, ghi một bài học vào `plans/reports/` và một ca kiểm nếu lỗi lặp lại.
- [ ] Nối thú, giáp, đồ vật vào gói Godot kèm shader. EXE xem và thay đồ, không tạo hình.
- [ ] Chạy bộ 6 đề. Ghi thời gian máy, số ảnh, số lượt, phiếu còn lại.
- [ ] Cập nhật [README](../../docs/README.md), [hướng dẫn agent](../../docs/agent-guide.md), AGENTS.md. Bỏ câu nói tạo vật thể mới nằm ngoài phạm vi khi đã có bằng chứng.
- [ ] Đóng gói và thử trong dự án sạch theo quy trình hiện có.

## Đạt khi

- 6 trên 6 đề qua phép đo mức `block`, 0 kết quả sai mà báo thành công.
- Đưa lại ảnh sói tuyết do engine tạo thì ra nhân vật sói, không ra người cầm cung.
- Mỗi model dùng tối đa một bản vẽ, 4 lượt sửa, 8 ảnh kiểm.
- Agent mới chỉ đọc tài liệu trong repo chạy được một đề.
