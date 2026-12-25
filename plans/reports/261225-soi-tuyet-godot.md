# Sói tuyết và bộ nhân vật Godot 4.8

**Bàn giao mẫu thử ngày 25/12/2026.** Mục tiêu là một sói hai chân trưởng thành cao 176 cm, khăn quàng tháo được và dao găm đổi được khi đang đi. Kiểm tra bằng Godot 4.8.stable.official.6b1d9928d, Windows, Forward+, Vulkan, RTX 3060. Các số dưới đây thuộc lượt thử này.

## Tái hiện

- Dùng câu lệnh sói tuyết trong [hướng dẫn](../../docs/agent-guide.md) hoặc `--preset wolf`. Đối chiếu [công thức](../../results/soi-tuyet/recipe.json) và [scene](../../results/soi-tuyet/character.tscn). Chỉ kiểm tra mặt thì dùng `--focus face`.
- [Trước khi chỉnh bờm](../../shots/wolf-before-mane.png) và [sau khi chỉnh](../../logs/qa/kiem-tra-soi/face.png) cùng bốn góc. Đường viền sau đầu đã có cụm lông dài, gáy rõ hơn khi nhìn nghiêng. Nhiều mảng bờm và lông má còn nhọn, lặp nhịp, cần xem ở cự ly gần. [Toàn thân](../../results/soi-tuyet/front.png) · [Lưng](../../results/soi-tuyet/back.png) · [Chuyển động](../../release/Soi-Tuyet-Godot.mp4).
- [Video tham khảo](https://www.youtube.com/watch?v=VeOU0FnTjjc) dùng cho định hướng mỹ thuật. Hồ sơ này không có cặp khung hình tham chiếu cùng góc và mốc giây đủ để kết luận đạt độ tương đồng. Ảnh và video liên kết cục bộ là kết xuất của Aster.

## Đã sửa và kiểm tra lại

| Vấn đề | Thay đổi và bằng chứng |
|---|---|
| Trạng thái cũ có `Build` kiểu chuỗi, trạng thái mới là số | [Compare.area](../../godot/agent/compare.gd) kiểm tra kiểu trước khi so giá trị. [Bài thử QA](../../godot/tests/qa-test.gd) bắt trường hợp này và yêu cầu chọn vùng thân. 48 kiểm tra đạt. |
| Lệnh kiểm tra trong hướng dẫn báo lỗi giả trên 20 dòng có `skull_error_mm` | Giới hạn mẫu tìm kiếm ở thông báo `ERROR:`, kiểm tra mã thoát và dấu kết thúc của từng bài. Chạy lại đúng đoạn PowerShell trong [quy trình cải tiến](../../docs/improve-engine.md). |
| Mẫu cũ 28 xương, bộ sinh mới 44 xương, danh sách GLB thiếu sáu mảnh | Dựng đầy đủ, bake, xuất lại từ mô tả hoặc công thức, kiểm tra lại các món, màu và dáng cũ. Ngọc Lan và from-image dùng công thức cũ vì không có ảnh đầu vào đã xác nhận trùng dữ liệu ban đầu. Không dùng hai lượt xuất này để chấm năng lực nhận dạng. |

## Bằng chứng kỹ thuật

- [QA sói](../../logs/qa/kiem-tra-soi/report.json) đo 144 tư thế trong Idle, Walk và Salute. Đỉnh sọ 176 cm, đỉnh tai 188,75 cm, sai lệch tiếp đất lớn nhất 1,4 mm. Có 148.138 tam giác ở lưới gần. Chưa đo trượt ngang hay mọi va chạm vải.
- Kiểm tra 67 GLB, 299 biến dạng, 2.221 kiểm tra trang bị, 8.838 kiểm tra chuyển động phụ. [Kết quả thử tầm vóc](../../logs/fit-test.json) gồm các mẫu đối chứng người, trẻ và người cao tuổi.
- Trong EXE, đo không ảnh, xem mặt lần đầu 262.144 pixel, lặp lại cùng cấu hình trả `cached` với 0 pixel mới. Các số này chỉ đo lượng ảnh trả về.
- [Đo GPU](../../logs/benchmark-wolf.json) bằng `--resolution 1280x720 --disable-vsync --script res://tests/benchmark.gd -- wolf`. Ở 6,5 m với ngưỡng LOD 1, một sói dùng 43 lệnh vẽ và 1,38 ms mỗi khung. Mười hai sói dùng 516 lệnh vẽ và 2,25 ms. Trung bình 60 khung sau làm nóng trong cảnh thử, chưa tính màn chơi hoàn chỉnh.
- ZIP chứa 8 scene. Thử thêm scene do EXE sinh được 9/9 trong dự án trống. [Dao và khăn](../../logs/soi-tuyet-base.png) → [đổi kiếm và tháo khăn](../../logs/soi-tuyet-swap.png). Thử lại trên [vệ binh](../../logs/ve-binh-swap.png). Clip vẫn chạy. Các cặp ảnh tương ứng giữa EXE và gói trùng từng byte. Nội dung scene trùng sau khi bỏ mã tài nguyên và mã node do Godot tự cấp.

## Chưa duyệt sản xuất

Tiếp theo, đối chiếu đường viền mõm, bờm và độ mềm của lông với hình tham chiếu có quyền sử dụng ở cùng góc. Kiểm tra khăn, đuôi và cán vũ khí khi xoay gấp, đổi độ dài chân và thay áo. Cần ngân sách máy đích thực, kiểm tra UV và duyệt mỹ thuật trước khi kết luận chất lượng AAA.
