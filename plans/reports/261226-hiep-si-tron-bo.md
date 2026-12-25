# Hiệp sĩ giáp nặng: trọn bộ

26/12/2026, Godot 4.8. Bản thử, chưa vào tủ đồ, chưa đổi shader chung. Tiếp theo [phần thân trên](261226-hiep-si-than-tren.md).

![Đồ cũ và bộ mới](../../props/out/knight/before-after.jpg)

## Gồm những gì

| Món | Tam giác | Dựng ở |
|---|---|---|
| Ngực, lưng, đai, tấm đùi | 25.798 | `forge/knight.py` |
| Tay và găng thép | 21.220 | `forge/knight.py`, `gauntlet` trong `forge/knight_harness.py` |
| Vai | 10.668 | `forge/knight.py` |
| Mũ mở mặt, tấm che lật lên, lông mũ | 14.340 | `forge/knight_harness.py` |
| Đùi và gối | 18.000 | `forge/knight_harness.py` |
| Ống chân và giày | 10.418 | `forge/knight_harness.py` |
| Kiếm | 1.712 | `forge/knight_arsenal.py` |
| Khiên | 6.824 | `forge/knight_arsenal.py` |
| **Cộng** | **108.980** | |

Các món cũ được thay cộng lại là 98.536 tam giác (gồm cả tóc vì mũ che tóc), nên bộ mới nặng hơn khoảng 11%. Chưa đo tốc độ khung hình.

Dựng lại: `python forge/knight_set.py`, rồi `godot --path godot --script res://tools/trial.gd -- knight warden`. Thêm tên nhân vật khác ở cuối, ví dụ `scout`, để mặc bộ này lên dáng người đó.

## Đã thử

- Ba dáng người: `warden`, `jade`, `scout`. Chín động tác, mỗi động tác một khung: đứng, đi, chào, thủ, đâm, xông lên, nhặt, rút kiếm, trúng đòn.
- Ngón găng dùng đúng thế nắm của bàn tay gốc, nên ôm được cán kiếm và khiên.
- Đổi màu vải thì khiên, lông mũ và huy hiệu đổi theo.
- Đồ cũ dựng lại bằng mã hiện tại vẫn giống từng byte với `models/`.

## Lỗi đã gặp

| Thấy gì | Nguyên nhân | Sửa ở |
|---|---|---|
| Mặt trong khiên màu xanh nhạt | Thứ tự tam giác ngược với pháp tuyến | `shield` |
| Men đỏ lóa trắng | Ánh thép cộng vào mọi màu; đo độ đậm theo hiệu số nên màu tối bị coi là thép | `godot/tools/trial.gd`, dùng tỉ lệ thay cho hiệu số |
| Khe hở trên đỉnh vai | Vòm không khép ở cực | `shoulders`, thêm nắp |
| Gáy lộ da | Cổ giáp thấp hơn mép mũ | `chest`, thêm cổ lót |

## Còn thiếu

- Chưa chạy phép đo xuyên thân, mới xem bằng mắt ở các khung đã chụp. Khi đứng thế thủ, khớp gối hở lớp lót tối.
- Chưa thử dáng trẻ em và dáng già.
- Muốn dùng trong game phải thêm vật liệu `plate` vào shader và danh sách vật liệu, rồi đăng ký tám món vào `slots.gd`.
- Giáp vảy rồng làm đối chứng cho `plate` chưa dựng.
