# Hiệp sĩ giáp nặng: thử phần thân trên

26/12/2026, Godot 4.8. Bản thử, chưa vào tủ đồ, chưa đổi shader chung.

![Trước và sau](../../props/out/knight/before-after.jpg)

| Trước | Nguyên nhân | Sửa ở |
|---|---|---|
| Giáp ôm như áo, viền như dây dán | Mỗi tấm chỉ là một lớp mặt không bề dày | `forge/plate.py`: tấm có thành, mép vát, viền nổi, lòng lõm, sống gấp |
| Vai mất khối sau tua vàng | Áo choàng vải và dây chuyền phủ lên | `forge/knight.py`: chỏm vai, ba lá chồng, chắn cổ |
| Thép lẫn với vải xanh | Thép pha xanh, không có nét viền | `godot/tools/trial.gd`: thép xám trung tính, có vệt sáng tối và nét viền |

Số tam giác tương đương bốn món cũ (`cuirass`, `plate-arms`, `aegis`, `belt`: 50.058).

Dựng lại: `python forge/knight.py`, rồi `godot --path godot --script res://tools/trial.gd -- knight warden`.

## Bài học

- Shader vẽ sợi vải lên mọi vật liệu có số từ 11 trở lên. Vật liệu cứng mới phải loại ra, nếu không sẽ có sọc mảnh.
- Mảnh đối xứng sẽ bị lật mặt nếu chỉ đảo hướng pháp tuyến; phải đảo cả thứ tự tam giác.

## Còn thiếu

- Chân, giày, kiếm vẫn là đồ cũ. Tay chưa có găng, chưa có mũ.
- Mới chụp trên dáng `warden` với ba động tác. Chưa đo xuyên thân ở dáng khác.
- Giáp vảy rồng làm đối chứng cho `plate` chưa dựng.
