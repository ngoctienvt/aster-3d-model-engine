# Ngọc Lan • tay áo và tà váy

Đã sửa và kiểm tra lại ở dáng chữ T. [Công thức](../../results/ngoc-lan-pixal/recipe.json) · [Ba góc](../../results/ngoc-lan-pixal/preview.png) · [Godot](../../results/ngoc-lan-pixal/report.json)

- Pixal3D cục bộ trên RTX 3060 dùng BiRefNet có sẵn, nạp từng khối và giải mã riêng hình học. Lưới 4.602.672 tam giác có hai cụm ngoài tay. Chỉ loại chúng khi đo mặt cắt trong measure.py. Không dùng texture sinh tự động.
- Lần dựng đầu có lớp lót xuyên cổ tay, cổ áo thành chữ X và mũi giày xuyên đế. Sửa tiết diện ở robes.py, dùng profile.json để chỉnh tay áo, tóc và độ xòe trong geometry.py. Kiểm tra lại bằng Blender 5.2.2.
- Bản cuối 34.120 tam giác, 115 phần. Kiểm tra cạnh từng lưới và kết nối bằng BVH, không phát hiện cạnh hở hoặc cụm rời. Godot 4.8 lưu rồi nạp lại scene, đủ map. Cảnh báo chứng chỉ hệ thống và lỗi ghi thumbnail Blender không cản trở xuất tệp.
- Còn mở khi xem gần ở góc nghiêng. Mặt dùng nét từ ảnh gốc, ngón tay và lọn tóc giản lược. Chưa có rig hoặc thử biến dạng. Phần lưng suy dựng từ một góc.

## Lượt dựng lại theo Pixal3D đủ màu

Đã sửa và kiểm tra lại phần hình khối mặt và tay áo. [Công thức](../../results/ngoc-lan-silk/recipe.json) · [So sánh](../../results/ngoc-lan-silk/comparison.png) · [Góc nhìn](../../results/ngoc-lan-silk/turnaround.png) · [Kiểm tra](../../results/ngoc-lan-silk/report.json).

- Đầu vào chính diện như lượt trước, Pixal3D 1024 seed 42. Bản trước chỉ sử dụng vài kích thước nên mất khối sống mũi, mí và nếp áo. Bản mới dùng thể tích Pixal3D trực tiếp. Hình học gốc có chân tách khỏi thân. Giữ cụm lớn nhất ngay sau khi hàn đỉnh sẽ mất cả giày.
- Trong thư mục riêng ngoc-lan-silk, envelope.py nối phần khuất dưới váy trước khi tách cụm, hands.py dựng lại ngón. retopo.py và seal.py tạo bề mặt tam giác kín và UV mới. bake.py chuyển normal và độ che khuất, finish.py xử lý màu Pixal3D, nét mặt và thêu. Dựng các điểm nhấn ở mắt, tóc và trang sức riêng trong Blender. Không thay bộ sinh dùng chung.
- Thân 123.964 tam giác, tổng 146.188. Blender 5.2.2 kiểm tra 101 cụm tiếp xúc ở tư thế nghỉ. Godot 4.8 nạp lại scene có 19 xương, 9 mesh và không có trọng số sai. Đã thử hạ vai 23 độ trong Blender. Cảnh báo kho chứng chỉ hệ thống và lỗi tạo thumbnail ngoài dự án không ảnh hưởng các tệp chính.
- Còn mở ở cận cảnh tóc, gấu váy và mặt bên. Trang phục liền thân, không có cơ chế thay đồ, chưa thử bước đi hay mô phỏng vải. Tư thế thử chỉ xuất ảnh. Bản cũ nằm nguyên tại ngoc-lan-pixal.
