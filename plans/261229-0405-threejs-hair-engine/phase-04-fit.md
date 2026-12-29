---
phase: 4
title: "Tự khớp theo ảnh và kiểm tra từng vòng"
status: pending
priority: P1
dependencies: [3]
---

# Tự khớp theo ảnh và kiểm tra từng vòng

## Tái sử dụng công cụ

Đọc forge/anime_vision.py, anime_score.py, hairdeck_author.py và [hairdeck_eval.py](../../forge/hairdeck_eval.py). Tách phần chấm chung khỏi mặc định Vân Tước/R3. Kiểm cả cache có khóa theo hash ảnh, camera, mask, mốc và phiên bản. Thiếu ảnh chuẩn phải báo không đo được.

1. Căn bằng mốc mặt đã khóa. Tạo mặt nạ tóc, vùng bỏ qua phụ kiện và vùng bị che. So riêng ngôi, đường chân tóc, mái, đỉnh, hai mai, gáy và ngọn nếu thấy. Lưu IoU gốc và sạch, khoảng cách biên hai chiều chuẩn hóa theo bề rộng đầu, sai số vị trí mốc và phần dư/thiếu. Không dùng góc do engine tự suy ra làm dữ liệu thật.
2. Chọn khởi điểm theo thứ tự nguồn người dùng chỉ định, kiểu thư viện phù hợp, HairDeck khi thiếu kiểu. Chỉ sinh một đợt seed theo giới hạn hiện có. Lưu cache và thứ hạng. Khi không có ảnh, dùng mô tả và thông số, tắt điểm giống ảnh.
3. Loại ứng viên vi phạm khóa, mắt, lưới hoặc va chạm nghiêm trọng. Với phần còn lại ưu tiên vùng sai lớn có độ tin cậy cao. Dịch ngôi và thể tích trước, sau đó độ cong mai và ngọn. Mỗi bước thử tăng/giảm một nhóm tham số trong biên catalog. Chấm trên vùng nhìn thấy, phạt đổi quá xa nguồn và suy giảm góc khác. Công bố trọng số trước khi so, không thay để làm đẹp số.
4. Ngân sách thử đề xuất 4 vòng, tối đa 3 biến thể/vòng, dừng sau 2 vòng không tiến bộ. Đo nhanh mask nhỏ rồi render đầy đủ ứng viên thắng. Nếu điểm hòa, giữ bản ít thay đổi. Nếu góc bên hỏng hoặc kiểm tra cuối thất bại, quay lại bản hợp lệ gần nhất. Không chạy lại inference trong vòng chỉnh.
5. Xuất hair-review.json ngắn gồm ID, hash, chỉ số theo vùng, độ tin cậy, cảnh báo, thay đổi đã thử, lý do dừng và hành động tiếp. Một ảnh 4 góc 960×240, chỉ mở crop lỗi khi cần. Tách log đầy đủ khỏi ngữ cảnh agent.

## Qua bước khi

- [ ] Test ảnh thiếu mốc, phụ kiện che, lật ảnh, không có mask, vùng rỗng và cache sai nhân vật. Không lấy điểm của Vân Tước cho Liên hoặc mẫu khác.
- [ ] Với cùng seed tái hiện lựa chọn trong sai số đo đã xác lập. Có bảng lượt đầu, sau tự khớp và sau chỉnh tay. Không nhận bản xấu hơn chỉ vì IoU cao.
- [ ] Đo số lần gọi AI, render, thời gian và số tham số agent phải sửa. Trượt ngân sách phải có lý do và bản hợp lệ dự phòng.
