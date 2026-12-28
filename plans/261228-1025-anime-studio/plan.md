# Đầu Anime trong Aster

- Mục tiêu giữ từng nhân dạng, tách vùng sáng tròng mắt, đường mi, bóng mái, tông sáng tối và viền tóc theo góc. Yên là mẫu mắt hẹp. Mai, Ngọc Lan và Mei cũ làm đối chứng. Giữ nguyên nhân vật gốc. Chuyển trực tiếp các hàm GLSL trong repo ZaneAtega sang Godot. Dùng tài nguyên Aster tự dựng.
- Đo và lưu ảnh cùng điều kiện trước và sau. Kiểm chiều nghiêng, chớp và nháy, chuyển ánh sáng, tầm chơi. Dùng công thức cơ sở từ results/aster-anime.
- Cập nhật bộ sinh và shader, bảo vệ đầu cũ, kiểm 128 biến thể, xuất, kiểm tra gói độc lập và chạy bản Windows riêng.

## Tích hợp shader Godot theo yêu cầu bổ sung

1. Đối chiếu tám repo, xác thực commit, điều khoản, khả năng chạy với Godot 4.8, chi phí và phần trùng. Chỉ mang vào các hàm dùng thật và giữ thông tin tác giả.
2. Thử ánh sáng điều khiển từ DirectionalLight3D khi chạy và trong editor. Giữ API đặt hướng tay, điều khiển riêng nhân vật và lớp cũ.
3. Kiểm tra thêm điều khiển sắc độ vật liệu, bề rộng viền trên màn hình, khoảng cách chơi. Lưu ảnh Godot cùng góc trước và sau, kiểm tra đổi mẫu và bật tắt.
4. Kiểm lại shader, shader include, scene, gói nhập, EXE thử, tài liệu dùng và nhật ký. Không dùng nhân vật, bản đồ vật liệu, nhạc hoặc dữ liệu của game từ các demo.
