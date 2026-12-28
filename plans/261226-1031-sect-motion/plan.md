# Chuyển động võ phái

Đã chạy bốn bước cho phòng xem cục bộ. [Kết quả và giới hạn](../reports/motion-261226-1031-sect-motion.md).
1. Đọc danh sách 19 model GLB có sẵn, xác minh khớp bằng tọa độ cùng hệ cha con. Không sửa game, không lấy lưới hay texture.
2. Chuyển tư thế về rig 44 xương, đo tốc độ cổ tay và nhịp, xử lý tiếp đất và vòng lặp. Giữ từng nguồn riêng, tách thế cưỡi và mục ngoài chiến đấu.
3. Chạy từng clip trong Godot 4.8 trên Sói Tuyết và mẫu đối chứng, render song song xương tham chiếu và nhân vật. Ưu tiên đứng, đi, đánh, kỹ năng.
4. Tạo thư viện dùng riêng trên máy, danh mục và công cụ xem. Kiểm tra lại thư viện gốc, ghi giới hạn và hướng tái hiện.

## Bổ sung theo yêu cầu đưa vào EXE

Đã bàn giao và kiểm tra lại từ release ngày 26/12/2026. [Bằng chứng](../reports/motion-261226-1031-sect-motion.md#bản-windows).

1. Giữ bản phát hành cũ, bake thư viện studio riêng gồm 190 clip hợp lệ, nhúng vào EXE Windows. Tách khỏi tài nguyên scene dùng chung.
2. Cho chọn 19 nhóm theo tên tiếng Việt, dùng đúng hiệu chỉnh tiếp đất và trang bị, giữ các thao tác phòng xem cũ.
3. Kiểm tra số clip, phát thử, thay đồ, lưu và mở lại scene trong dự án sạch. Thử bản Windows độc lập, xác nhận trước khi thay EXE trong release.
