# Brief: Kẻ Hát Sương (`frost_singer`)

## 3 dấu hiệu nhận diện ở khoảng cách chơi (4–14 m)
1. **Vòng nhạc băng hình bán nguyệt (`halo`)** với 5–7 chóp băng nhọn lơ lửng ngay sau mũ trùm.
2. **Áo choàng thánh đường xám than dài kết tinh gai băng trắng ngà dọc gấu áo**, kèm khăn vai trắng ngà chạm vòm Gothic.
3. **Gậy chuông băng cao cầm tay phải** có lồng chuông Gothic chứa tinh thể phát sáng tím (`#c9a8ff`).

## Phân tách quan sát được vs suy đoán
- **Quan sát rõ từ `design.jpg` (Front `0°`, Side ~`+75°`, Back `180°`):** Mũ trùm nhọn che mặt chỉ lộ mắt tím & mặt nạ đá nửa dưới, khăn vai trắng ngà, tay áo loe, gậy chuông tay phải, vòng nhạc băng sau đầu, gấu áo viền tinh thể băng.
- **Vùng khuất / suy đoán khi dựng 3D:** Mặt trong gấu áo và bàn chân dưới áo choàng dài (dựng dáng lơ lửng `drift`, gấu áo kín dưới chân để không lộ khoảng trống khi lơ lửng); góc nghiêng giữa lệch ~15° so với 90° nên độ dày trước–sau thân/mũ trùm suy ra từ tỷ lệ đối xứng Front/Back.

## Ràng buộc kỹ thuật & game
- **Chiều cao:** ~2,00 m tới đỉnh vòng nhạc, gốc `(0,0,0)` dưới gấu áo, hướng `+Z`.
- **Ngân sách:** ≤ 15.000 tam giác, texture 1024px, GLB ≤ 3 MB, trùng `ink_bamboo_mage` < 85%.
- **Vật liệu:** `body` (vải áo, mũ, mặt nạ đá), `ice` (khăn vai phủ băng, vòng nhạc `halo`, gai băng gấu áo, đầu gậy).
- **Clips (30 fps tại chỗ):** `idle`, `walk` (`drift`), `hymn` (windup `2.60s`), `notes` (contact `0.80s`), `hop` (`0.50s`), `hurt` (`0.35s`), `stagger`, `death` (`1.60s`).
- **Sockets & xương phụ:** `head`, `socket_glint`, `socket_cast`, `socket_halo` (xương riêng cho vòng nhạc xoay/rung), `robe_f`/`robe_b` (`hem_weights` liên tục).
