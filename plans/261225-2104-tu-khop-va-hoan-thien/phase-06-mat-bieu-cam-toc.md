# Bước 6. Mặt, biểu cảm, tóc

**Kết quả.** Nhân vật người có mặt rõ cấu trúc, đổi được biểu cảm, tóc có khối. Đây là bước khó nhất và cần người dùng duyệt nhiều nhất.

## Lỗi nhìn thấy hiện nay

Từ [chân dung học việc](../../results/hoc-viec/portrait.png): chân tóc ở tai có vệt đen, bóng trên má bên phải bị loang, cổ áo và vạt áo có mép răng cưa. Dùng làm phiếu lỗi đầu tiên.

## Việc làm

- [ ] Chọn nền đầu: so đầu hiện tại với Human Base Meshes (sau khi xác nhận giấy phép). Tiêu chí là đường lưới vòng quanh mắt, miệng và khả năng nhắm mắt, há miệng.
- [ ] Mốc mặt theo tỉ lệ: mắt, chân mày, mũi, miệng, cằm, tai. Dùng cho khớp hình và đa dạng gương mặt.
- [ ] Bóng mặt có kiểm soát: chỉnh pháp tuyến hoặc bản đồ ngưỡng bóng theo hướng sáng. Thử cả hai, chọn theo 8 hướng đèn.
- [ ] Biểu cảm: 12 dạng cơ bản ghép thành thường, vui, giận, buồn, sợ, đau. Kèm chớp mắt và liếc.
- [ ] Tóc từ đường dẫn: khối lớn, khối vừa, sợi lẻ. Dải sáng tóc. Xương nảy cho lọn dài. Mở rộng `forge/tresses.py`.
- [ ] Nhân vật thử: nữ kiếm sĩ, rồi ông lão với nếp nhăn và râu. Nhân vật thứ ba là một mẫu cũ dựng lại mặt để đối chứng.

## Đạt khi

- Ở 8 hướng đèn, bóng mặt không có mảng rời nhỏ hơn 1% diện tích mặt.
- Nhắm mắt kín, há miệng không hở lưới, răng không xuyên môi.
- Người duyệt không được gợi ý nhận đúng cảm xúc ở ít nhất 5 trên 6 ảnh.
- Ba nhân vật phân biệt được qua hình bóng đầu ở 64 px.
- Người dùng chọn bản mới khi so cặp giấu tên ở ít nhất 2 trên 3 nhân vật.
