---
phase: 7
title: "Chuyển động và va chạm có kiểm chứng"
status: pending
priority: P1
dependencies: [6]
---

# Chuyển động và va chạm có kiểm chứng

## Phân biệt bản bake và runtime

Đọc [motion runtime](../reports/motion-261228-three-motion-runtime.md), [Springs](../../three/motion/springs.js), animator.js, rig.js, forge/three_skin.py, check-hair-contact.py và check-hair-r4-motion.py. Kiểm phiên bản mã hiện tại trước khi tin báo cáo cũ.

1. Ghi trace theo từng đường chạy gồm clip GLB, viewer offline và Animator trong game. Liệt kê node thực điều khiển Mane/Ends, driver, danh sách rods, trọng số, thứ tự cập nhật và colliders. Springs bỏ qua node đã có driver. Chứng minh thay đổi có tác dụng lên điểm tóc thực, tránh ghi đè clip hai lần.
2. Xây kiểm tra offline bằng vùng bao phân cấp để tìm cặp tam giác tóc/thân và tóc/mặt gần nhau, rồi kiểm giao tam giác thực. Loại phần gốc gắn chủ ý theo vùng công khai. Dùng ca biết trước gồm cắt cạnh không có đỉnh lọt, chạm tiếp tuyến và cách xa. Báo số giao, vùng, clip, khung, lọn và ảnh. Chỉ báo mm xuyên khi phương pháp tính độ sâu hợp lệ. Phép đo R4 cắt ở 8 mm chỉ dùng đối chứng.
3. Nếu lỗi nằm trong pose bake, sửa đường dẫn, khoảng hở và trọng số tóc ở nguồn. Nếu lỗi runtime, mở rộng Springs hiện có bằng profile riêng, capsule theo kích thước cổ, hai vai và lưng, bán kính bó tóc và lấy mẫu dọc đoạn. Sau đẩy ra, ràng buộc chiều dài và góc, giảm vận tốc hướng vào. Giữ bước thời gian cố định, giới hạn bước bù, reset khi teleport. Không thêm solver trùng.
4. Với hai đuôi, kiểm số chuỗi thực. Nếu rig chung chỉ cho chuyển động chung, ghi giới hạn, thử trọng số khác nhau. Không tự đổi 80 xương. Đối chứng tóc ngắn và vải để tránh ảnh hưởng ngoài ý muốn.
5. Lặp Idle/Walk/Salute 48 mẫu mỗi clip, quay ±45° cùng điều kiện R4, lia nhanh, dừng, đổi clip, chạy và đánh nếu runtime hỗ trợ. So 30/60/120 fps, bật/tắt spring, camera sau và nghiêng. Dùng ma trận sau cập nhật runtime khi kiểm viewer. Không gán kết quả Python cho runtime.

## Qua bước khi

- [ ] Vân Tước đạt 0/144 mẫu đỉnh trong thân và không có giao xuyên ngoài vùng cho phép ở các khung kiểm tam giác. Thử xoay hai hướng không còn xuyên thấy được. Lưu kết quả bake và runtime riêng. Còn lỗi thì giữ bước mở.
- [ ] Không giật khi reset, rời chân, xuyên mặt, rung kéo dài hoặc kéo dài chuỗi. Ghi thời gian CPU và test hồi quy trong three/tests. Nếu kiểm tra chỉ áp dụng thân kín figure, báo không áp dụng trên mẫu khác và dùng kiểm tam giác thay thế.
