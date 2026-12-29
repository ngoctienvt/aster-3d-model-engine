# Brief: Sói Sương (`frost_wolf`)

## 3 dấu hiệu nhận diện ở khoảng cách chơi (4–12 m)
1. **Bờm gai băng dựng ngược màu trắng ngà (`#e6ebf0`)** chạy dọc từ sau tai xuống hết gáy–vai trên nền thân lông xám than tối (`#3d414d`).
2. **Đuôi kết tinh chóp băng vát cạnh** tạo đối trọng hình bóng với phần đầu khi chạy và vồ.
3. **Mảng giáp đá bazan nứt tím (`#c9a8ff`)** ốp dọc hai vai, ống chân trước và đùi sau, kèm đôi mắt tím sáng mảnh.

## Phân tách quan sát được vs suy đoán
- **Quan sát rõ từ `design.jpg` (3 góc: Front `0°`, Side `-90°`, Back `180°`):** Hình dáng toàn thân 4 chân, bố cục gai bờm băng, giáp đá ở vai/chân, đuôi chóp băng, mắt & vết nứt tím trên mặt và khớp vai.
- **Vùng khuất / suy đoán khi dựng 3D:** Phần bụng dưới, kẽ giữa bốn chân, lòng bàn chân và bên trong khoang miệng (hàm dưới mở khi gầm `pincer`). Mọi phần khuất giữ tông lông xám than `#23252e`–`#3d414d`, không thêm chi tiết vụn.

## Ràng buộc kỹ thuật & game
- **Chiều cao:** ~1,42 m tới chóp tai/bờm (~1,05–1,2 m ở vai), gốc `(0,0,0)` giữa 4 chân, hướng `+Z`.
- **Ngân sách:** ≤ 15.000 tam giác, texture 1024px, GLB ≤ 3 MB, trùng `ink_wolf` < 85%.
- **Vật liệu:** `body` (lông + giáp đá), `ice` (bờm băng + chóp đuôi băng).
- **Clips (30 fps tại chỗ):** `idle`, `walk`, `run`, `pounce` (contact `0.50s`), `pincer` (contact `0.70s`), `feint` (`0.35s`), `hurt` (`0.35s`), `stagger` (`1.50s`), `death` (`1.60s`).
- **Sockets:** `head`, `socket_glint`, `socket_jaw`.
