---
phase: 5
title: "Kiểm tra hình học, khóa nhận diện và chuyển động"
status: done
priority: P1
dependencies: [4]
---

# Kiểm tra hình học, khóa nhận diện và chuyển động

## Cổng kỹ thuật

Áp dụng cho bản D và mọi bản tối ưu được giao. Đọc forge/check-hair-contact.py, forge/check-hairdeck.py, forge/three_skin.py và three/inspect.js. Chỉ sửa trọng số tóc khi có bằng chứng.

1. So dữ liệu giải mã của anime gồm từng morph, body, rig, ma trận bind và clip với R3. Không dùng hash toàn GLB làm phép kiểm khuôn mặt. So phần mặt không bị tóc che với cùng ánh sáng, cho phép bóng mái thay đổi đúng vị trí.
2. Đếm tam giác suy biến, chỉ mục lỗi, NaN, đảo chiều, nắp và thành, cạnh không đa tạp, hướng lọn gãy và tổng trọng số. R3 có 212 cạnh hở theo chỉ mục ở scalp, kiểm tra vị trí và đường nối trước khi kết luận. Không che lỗi bằng double-sided.
3. Kiểm vùng mắt gần tại 0°, ±35° bằng mask có và không tóc. Giữ đồng tử và diện tích mắt gần 100% như R3 tại ba góc này. So trán, mi, tai và hai má khi chớp mắt, quay đầu và biểu cảm có sẵn.
4. Đo lại Idle, Walk, Salute mỗi clip 48 mẫu với sai số cũ 0,1 mm. Xem cả lúc chuyển clip và các khung cực trị. Phép thử đỉnh trong thân không thấy hết giao tam giác, xuyên mặt hoặc tự cắt. Bổ sung kiểm tra tam giác quanh má, cổ, vai và lưng ở khung nguy cơ cao, loại tiếp xúc có chủ đích ở gốc. Ghi clip, thời điểm, lọn và ảnh lỗi.
5. Kiểm bó đuôi theo Mane/Ends, lọn trước theo Head/Neck/Chest. Tìm kéo giãn, trượt chân, xuyên vai và méo vệt sáng. Nếu thiếu clip chạy/chiến đấu, dùng chuyển hướng nhanh có kiểm soát để thử giới hạn và ghi rõ là thử tổng hợp. Không đổi rig, không thêm hệ vật lý hoặc clip gameplay vào bản xuất.

## Điều kiện đạt

- [ ] Mặt, morph, thân và rig trùng R3. Không có lỗi lưới mới, mặt lật, mắt bị che ở các góc chuẩn hoặc lọn rời.
- [ ] 0/144 mẫu có đỉnh tóc trong thân. Có ảnh và kết quả riêng cho các vùng kiểm bổ sung. Không khẳng định bao phủ clip chưa thử.
- [ ] Lưu test tái hiện cho mỗi sửa chung. Nếu không đạt, quay về tạo hình hoặc hướng lọn trước khi giảm lưới.
