---
phase: 3
title: "Sinh chân tóc và chỉnh mềm theo cụm lọn"
status: pending
priority: P1
dependencies: [2]
---

# Sinh chân tóc và chỉnh mềm theo cụm lọn

## Thực hiện theo thứ tự

1. Xuất chẩn đoán riêng scalp, lọn, viền, bóng mái từ [hairdeck_mesh.py](../../forge/hairdeck_mesh.py) và forge/anime_maps.py. Tái hiện mép ngang R4 và chữ V của R3. Đánh dấu nguyên nhân theo lớp trước khi sửa.
2. Tạo đường chân tóc theo bề mặt đầu, điều khiển bằng ngôi, độ cao giữa trán và chuyển tiếp thái dương. Nội suy mượt, giới hạn bởi vùng mắt và tai. Đưa gốc lọn bám theo đường mới với độ ảnh hưởng giảm dọc cung. Không hạ cả mái, không đổi hình đầu. Khi không thấy chân tóc, dùng mặc định ổn định.
3. Cho lọn dẫn điều khiển đường cong cụm. Nội suy chuyển vị sang lọn phụ theo khoảng cách và vùng khóa. Cho phép biến thiên có seed về bề rộng, độ cong, xoắn, chiều dài ngọn và khe. Không tự tạo tóc con khi chưa có ngân sách.
4. Làm mượt theo chiều dài cung, giữ điểm gốc, điểm buộc, điểm uốn chủ ý và hướng ngọn. Hạn chế độ cong theo bán kính tiết diện. Xử lý điểm trùng, cong ngược, đầu nhọn dạng kim, lọn rời. Giữ _clamp_folds và kiểm normal hiện có. Không làm thẳng tóc xoăn để giảm lỗi.
5. Chạy riêng từng thay đổi rồi ghép. Tái tính UV, hướng lọn, AO, shadow, skin weights và màu theo chiều dài khi hình đổi. Bảo vệ mốc chuyển màu và lọn gần đồng tử. Nếu trượt kiểm tra, giảm biên độ rồi hoàn nguyên vùng đó.

## Qua bước khi

- [ ] Ảnh phẳng không shader ở 0°, ±35°, ±90°, sau, cận trán và toàn thân 158 px cho thấy ngôi có hướng mọc, không lộ mép mũ, không khe da nhọn, mai không chĩa ra trước. Kiểu bob không sinh đuôi.
- [ ] Test trên hai đầu khác tỉ lệ. Không NaN, lật mặt, gập nắp, mất hướng, sai trọng số hoặc hở mới ngoài biên scalp chủ ý. Lưới và morph ngoài tóc giữ nguyên.
- [ ] Có thể chỉnh riêng một bên mai bằng tham số, giữ bên còn lại và cụm khóa. Lưu ảnh trước/sau và diff tham số.
