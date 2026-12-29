# Brief: Ca Trưởng Sương (`frost_cantor`, Boss 1)

## 3 dấu hiệu nhận diện ở khoảng cách chơi (6–18 m)
1. **Dàn 6 ống đàn organ đồng cổ xỉn (`#9a8255`) gãy đầu đóng băng** tỏa hình cánh quạt đối xứng phía sau vai.
2. **Chiều cao áp đảo 3,5 m (gấp đôi Iuno)** với mũ tế lễ chẻ đôi đóng băng (`mitre`) và áo lễ dài hai tầng xẻ tà có đường sóng âm phát sáng tím (`#c9a8ff`).
3. **Gậy chỉ huy khổng lồ (~3,0 m) ở tay phải** đầu gắn vòng cộng hưởng đồng cổ ôm tinh thể tím lơ lửng.

## Phân tách quan sát được vs suy đoán
- **Quan sát rõ từ `design.jpg` (Front `0°`, Side `-90°` chuẩn tuyệt đối, Back `180°`):** Đủ 100% bố cục mũ mitre, mặt đá có mắt tím, khung đồng gắn 6 ống đàn sau lưng, khăn vai trắng ngà, hai dải lễ phục trước ngực, dải vải tay áo rủ, giáp gối/giày dưới tà áo và cây gậy chỉ huy.
- **Vùng khuất / suy đoán khi dựng 3D:** Mặt dưới khung ống đàn và phần chân phía trong lớp áo lễ dài (giữ chân & ủng đầy đủ bên trong để khi xoay quét `staff` hoặc bay nhẹ `duet` không bị hở đáy).

## Ràng buộc kỹ thuật & game
- **Chiều cao:** ~3,50 m tới đỉnh ống đàn cao nhất, gốc `(0,0,0)` giữa hai bàn chân, hướng `+Z`.
- **Ngân sách:** ≤ 50.000 tam giác, texture 2048px, GLB ≤ 6 MB.
- **Vật liệu:** `body` (áo lễ tối, đá mặt/tay, đồng cổ xỉn `#9a8255` có ORM kim loại riêng), `ice` (mũ băng, khăn vai băng, chóp băng trên 6 ống đàn, tinh thể gậy).
- **Clips (30 fps tại chỗ):** `idle`, `walk`, `staff` (contact `1.00s` đỏ), `baton` (contact `1.05s` vàng parry), `duet` (windup `3.20s`), `fan` (contact `0.90s`), `summon`, `parried` (`5.00s`), `stagger` (`2.60s`), `hurt` (`0.35s`), `death` (`1.60s`).
- **Sockets & xương phụ:** `head`, `socket_glint` (đầu gậy chỉ huy), `socket_staff_tip`, `socket_organ` (tâm dàn ống đàn), xương mềm cho tà áo & dải vải tay áo (`robe_f`, `robe_b`, `ribbon.L`, `ribbon.R`).
