# Bước 2. Tự khớp hình theo bộ phận

**Kết quả.** Agent mô tả cấu trúc, máy tự chỉnh tỉ lệ theo bản vẽ mà không làm mất chi tiết.

## Cách làm

Khớp từ thô đến tinh, mỗi tầng chỉ mở ít số:

1. **Toàn thân.** Tỉ lệ chung, vị trí từng nhóm (đầu, thân, chân, đuôi).
2. **Bộ phận.** Dời và co giãn từng bộ phận, chi tiết đi theo. Đã thử được với hổ.
3. **Đường cong.** Chỉ mở điểm giữa của thân và đuôi, khóa chỏm nhọn và bán kính nhỏ.
4. **Chi tiết.** Agent sửa theo phiếu lỗi, máy không tự động.

Hàm phạt: lệch hình bóng, lệch mốc, vùng màu, đi xa số ban đầu, bộ phận nuốt chỏm của bộ phận khác, mất liên kết. Nhận kết quả chỉ khi **không phép đo nào ở bước 1 tệ đi**. Nếu không, giữ bản trước.

**Đã đổi cách làm.** Máy uốn không gian bằng lưới điều khiển trơn thay vì dời từng bộ phận. Thiết kế gốc giữ nguyên trong `creature.py`, phần uốn nằm riêng ở `fit.json`. Bộ phận không rời nhau, xương, mắt và hoa văn đi theo. Vì vậy chưa cần tách toàn bộ số sang `spec.json`.

## Việc làm

- [ ] Tách số khỏi mã: `characters/<ten>/spec.json` chứa bộ phận, điểm, màu, mốc, xương. `tiger.py` và `wolf.py` chuyển sang dạng này, kết quả phải trùng bản cũ.
- [ ] Khai báo quan hệ thay cho tọa độ tuyệt đối: gắn lên, đối xứng, dọc theo đường, lặp đều. Bộ phận con đi theo bộ phận mẹ.
- [x] `props/fit/solve.py`: Gauss–Newton có phạt, 6 tiến trình, lưới 18 mm rồi 9 mm. Bắt đầu từ [bản thử](research/fit-parts-probe.py).
- [x] Tính lại riêng bộ phận bị đổi, lưu kết quả các bộ phận khác. Đây là chỗ tăng tốc lớn nhất vì hiện mỗi lần nhích đều tính lại cả con.
- [x] `props/fit/strokes.py`: nét khắc cục bộ lưu theo tọa độ của bộ phận: đẩy phồng, ép phẳng, rãnh, gờ, nếp dọc theo đường, kèm bán kính và độ sâu. Nét đi theo bộ phận khi khớp lại và chỉ nằm trong `spec.json` của nhân vật đó.
- [ ] `characters/<ten>/unique.py`: chỗ cho hình học riêng, cùng đầu ra với các bộ phận khác.
- [x] Ảnh chồng khớp trước và sau vào báo cáo.
- [x] `props/tests/test_fit.py`: làm lệch con hổ một lượng biết trước, máy phải tìm lại được.

## Đạt khi

- Sói (với bản vẽ bên vẽ lại đúng 90°) và hổ đạt ≥ 0,95 mặt trước, ≥ 0,93 mặt bên, số chỏm và số khối không đổi.
- Lệch nhân tạo 5% được sửa về dưới 1%.
- Một lượt khớp dưới 60 giây.
- Thêm một nét khắc trên má hổ chỉ đổi vùng đó. Ngoài bán kính nét, bề mặt lệch dưới 0,1 mm. Con sói không đổi.
- Đổi màu hay thêm chỏm chỉ sửa file số liệu.

**Dừng nếu** hai bản vẽ khác nhau đều không đạt. Khi đó giữ tầng 1 và để agent chỉnh tầng 2 theo ảnh chồng.
