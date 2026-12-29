# Brief: Vệ Binh Gương (`mirror_guard`)

## 3 dấu hiệu nhận diện ở khoảng cách chơi (4–12 m)
1. **Khiên gương băng hình lục giác cao ~1,65 m ở tay trái** (mặt gương băng sáng `#e6ebf0`, khung đá tối nứt tím `#c9a8ff`) — tách thành mesh rời `shield`.
2. **Giáp kỵ sĩ đá bazan góc cạnh** với **cặp giáp vai băng dựng sắc** và **mũ giáp Gothic chóp nhọn** có khe mắt tím ngang.
3. **Trường kiếm băng lưỡi rộng cầm tay phải** tách biệt hoàn toàn khỏi thân để bóng đen đòn Chém Vàng (`cut`) cực rõ.

## Phân tách quan sát được vs suy đoán
- **Quan sát rõ từ `design.jpg` (Front `0°`, Side ~`-80°`, Back `180°`):** Hình dáng toàn bộ giáp ngực/vai/đùi/ống chân, mũ chóp nhọn, khiên gương mặt trước + mặt sau tay nắm, trường kiếm ở góc Front & Back.
- **Vùng khuất / suy đoán khi dựng 3D:** Ở góc nghiêng giữa (`v2`), trường kiếm tay phải ẩn đi để lộ rõ giáp hông/đùi — hình khối độ dày kiếm lấy từ Front/Back; dây đai sau khiên đổi từ nâu nhạt sang xám than `#23252e` cho đồng nhất bảng màu Phó bản Băng; phần cẳng tay trái sau khiên dựng đầy đủ để khi khiên bật mở (`openT > 0`) không bị hở lưới.

## Ràng buộc kỹ thuật & game
- **Chiều cao:** ~2,20 m tới đỉnh mũ giáp, gốc `(0,0,0)` giữa hai bàn chân, hướng `+Z`.
- **Ngân sách:** ≤ 15.000 tam giác (kể cả khiên & kiếm), texture 1024px, GLB ≤ 3 MB, trùng `ink_bamboo_fighter` < 85%.
- **Vật liệu:** `body` (giáp đá bazan + khung khiên), `ice` (mặt gương khiên, giáp vai băng, lưỡi kiếm băng).
- **Mesh rời bắt buộc:** `shield` gắn cứng vào xương `shield` (trục xoay ở vai/cẳng tay trái để game hất mở 90° khi bị phá thế).
- **Clips (30 fps tại chỗ):** `idle`, `walk`, `bash` (contact `0.60s`), `cut` (contact `0.80s` vàng parry), `reflect` (`2.00s`), `parried` (`3.50s`), `hurt` (`0.35s`), `stagger` (`2.80s`), `death` (`1.60s`).
- **Sockets:** `head`, `socket_glint` (lưỡi kiếm tay phải), `socket_shield` (tâm mặt gương).
