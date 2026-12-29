# Đã sửa và kiểm tra lại · Marmor trong Three.js

Mục tiêu là giữ chuyển động thân người và cho phép vật gắn vào xương hoạt động độc lập. Nguồn là Marmor 0.8.0 c16e59d và ba [công thức](../../recipes/three-assets/solar.json) nguyên bản. Không có ảnh tham chiếu ngoài. [Hướng dẫn chạy](../../docs/three-assets.md).

| Nguyên lý khảo sát | Cách áp dụng |
|---|---|
| Ngôn ngữ pipe, dựng khối và chọn cạnh, loft, boolean, vật liệu và bake | Chạy CLI WASM của repo độc lập. Dùng thuật toán gốc qua script, không sao chép mã Rust. |
| rig.rs và animation.rs lưu pivot theo cha, đường cong, khớp, xương, shape key | Giữ hierarchy GLB. Mixer riêng đọc cờ marmor_loop. Kiểm tra socket spark, gem pulse, hai khớp và hai xương đuôi. |
| game_ready.rs phân bổ tam giác và tạo hull | Chọn một mức theo khoảng cách camera, ẩn mesh collision, giữ bản đồ vật liệu. |
| Lint, render CPU và xuất scene | Lưu ảnh, nguồn, số đo và SHA-256 từng GLB. Kiểm tra lại trong trình duyệt đích. |

Trước đây Studio chỉ mở nhân vật Aster. GLTFLoader trả về các clip nhưng không tự thiết lập phát một lần hay lặp theo extras. [Lượt đầu](../../results/solaris/first-pass.png) có giao khối ở trục, mặt cánh một màu. Tách các lớp theo chiều dày và gắn trang trí hai mặt bằng khớp cố định. [Kết quả](../../results/solaris/viewer-1440.png) và [bản hẹp](../../results/solaris/viewer-375.png). Khung máy và pha khác nhau nên ảnh chỉ dùng để nhận xét hình dáng.

Chrome offline, Three.js r187, RTX 3060. Ba mẫu 80 xương, mỗi mẫu được đo 144 khung hình trước lắp. [Kiểm tra sau lắp](../../results/solaris/accessory-check.json) trên cả ba xác nhận tay vẫn chuyển động khi cánh mở, socket đi 0,34–0,36 m trong phép thử, Fold giữ cuối, Glide lặp, xương đuôi đổi góc, vòng dùng texture 256 px và giảm 700 xuống 314 tam giác. Đã thử hủy lắp, sai xương, clip thiếu, lắp đồng thời và giải phóng. 19/19 test Node đạt. Studio có và không có phụ kiện đều qua 5 kích thước, tải và nhập lại GLB.

Ba GLB phụ kiện không có lỗi hoặc cảnh báo glTF, không còn cảnh báo giao khối từ lint ở tư thế dựng. Marmor vẫn báo vài cạnh giữ sắc và tự điều chỉnh góc bo cánh. Chưa đo xuyên vật thể trên mọi động tác, giải vật lý, hiệu năng thiết bị di động hay chuyển rig toàn thân. Chưa đánh giá các đường xuất CAD, in 3D và Blender. Marmor GPL-3.0-or-later nằm ngoài bản HTML. Xem NOTICE và LICENSE nếu phân phối lại công cụ.

Hoàn tác ở mức sử dụng bằng cách bỏ tùy chọn assets khi dựng bản mới hoặc gọi unmount trong game. Không thay đổi Godot.
