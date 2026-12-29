---
title: Tóc HairDeck cho Aster Three.js
status: in-progress
---

# Tóc từ ảnh

Phục vụ [Vân Tước](../261229-0039-van-tuoc/plan.md) và các nhân vật anime Three.js khác. Giữ mặt đã duyệt, bộ xương Aster và khả năng xem ngoại tuyến. Không thay Godot, không đưa model AI vào bản game.

- [x] Kiểm tra [HairDeck](https://github.com/hyz317/HairDeck/tree/2f954d5cc13185709af45dfa0940d4b9310b838c), dữ liệu gốc theo lọn, quy ước đầu và cách xuất. GLB có ống cam chỉ để kiểm tra chuỗi xương.
- [ ] Cài riêng Python 3.12 và trọng số. Gọi trình sinh tại máy với ảnh đơn, seed và nhật ký. Hỗ trợ nạp lại JSON khi không dùng GPU.
- [ ] Đưa lọn về đầu Aster, giữ UV và màu, gắn vào Head, Mane, Ends. Dùng đường xuất, khóa và bản xem Three.js có sẵn.
- [ ] Thử Vân Tước, ảnh đối chứng và mẫu cũ. Kiểm tra mặt, che mắt, trán, đuôi, chuyển động và GLB. Báo tách biệt phần tự động, chỉnh tay, lỗi còn lại.

Cách trở lại bản cũ là bỏ tùy chọn HairDeck và dùng công thức cũ. Không ghi đè đầu vào hoặc tài sản đã duyệt.
