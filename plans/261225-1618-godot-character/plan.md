# Nhân vật mô-đun cho Godot
Mục tiêu là một nhân vật nữ anime fantasy trưởng thành nguyên bản, thay trang phục khi đang chuyển động. Một ảnh hoặc một mô tả điều khiển quy trình tự động trong phạm vi mẫu hỗ trợ. Máy đích thử nghiệm dùng Godot 4.8 Forward+ trên Windows.

- [x] Khối hình, khuôn mặt, mắt, tóc, vật liệu. Kiểm tra ảnh trong Godot từ chính diện, góc nghiêng và phía sau.
- [x] Tạo thân mặc lớp lót và GLB rời cho từng món. Dùng chung xương, kiểm tra tư thế và thay trang bị giữa chuyển động.
- [x] Lắp nhân vật, thêm animation và công cụ xem, đo chất lượng khi chạy thật.
- [x] Giao diện cho Agent, đầu vào mô tả hoặc ảnh, nhật ký và kiểm tra lại từ đầu.
- [x] Đóng gói bản chạy thử, tài nguyên Godot, hướng dẫn, ảnh minh chứng và [báo cáo hạn chế](../reports/261225-soi-tuyet-godot.md).

## Mở rộng theo yêu cầu
- [x] Điều chỉnh chiều cao 60–225 cm, tỷ lệ riêng cho trẻ em, người trưởng thành và cao tuổi. Đo chiều cao và tiếp đất, thử lưu và nạp lại.
- [x] Tạo đầu riêng, hình thể điều chỉnh liên tục và tóc mới. Giữ xương gốc và biến dạng đồng bộ với quần áo.
- [x] Bổ sung trang phục khác phom, vũ khí, đồ tay phụ, trang bị trên lưng. Kiểm tra vị trí tay cầm.
- [x] Cập nhật giao diện, mô tả, bộ chọn ảnh, lưu và nhập lại công thức.
- [x] Kiểm tra các tổ hợp chéo, đo khi chuyển động, kết xuất và thử gói Godot độc lập.

Quy trình rà soát gồm kiểm tra phạm vi, thử tình huống biên, sửa lỗi, kiểm tra lại bằng headless và GPU.
Giới hạn là thư viện tham số hữu hạn, không hứa tái dựng tùy ý từ một góc ảnh. Không trích xuất tài sản của game tham chiếu. Không thay đổi ứng dụng trên máy hoặc tệp nguồn người dùng.

## Kiểm chứng thư viện mở rộng
- [x] 59 mảnh, 11 mẫu, 9 đầu và 7 kiểu tóc. Kiểm tra đủ 3 nhóm tuổi và chiều cao từ 60 đến 225 cm.
- [x] Bàn tay có biến dạng theo hướng tay cầm. Đo chuyển động đế giày trên 19 cấu hình và kiểm tra 10 món cầm tay.
- [x] Rà soát nhận dạng ảnh nền phức tạp, xuất bộ ví dụ, chạy bản Windows và dự án Godot sạch.

## Kiểm tra tiết kiệm ngữ cảnh
- [x] Một lần chạy đo chiều cao, biến dạng và tiếp đất theo clip. Không gửi ảnh khi chỉ cần số đo.
- [x] Chọn vùng thay đổi, ghép ảnh nhỏ, đối chiếu lần trước, bỏ qua khi không đổi. Tệp chi tiết lưu tại máy.
- [x] Đo diện tích ảnh, kiểm tra khi đổi dữ liệu, lặp lại, đầu vào xấu và bản Windows.

## Kiểm chứng theo video VeOU0FnTjjc
- [x] Đọc transcript và xác định các khâu của bản cuối. Dùng phong cách làm tham chiếu cho nhân vật gốc trong Godot 4.8.
- [x] Tạo bộ phận rời và quy tắc phối, bề mặt, mắt và chuyển động phụ có thể tái sử dụng. Cho gọi từ mô tả và lưu công thức.
- [x] Chụp khung hình gần, xa và chuyển động trên GPU. Kiểm tra ràng buộc xương, thay đồ, chiều cao, chi phí và khả năng mở độc lập. Ghi rõ giới hạn so sánh trong báo cáo.

## Hướng dẫn cho agent tiếp quản
- [x] Điểm vào dễ tìm, mục đích, phạm vi tự động hóa và ranh giới giữa model mẫu và bộ sinh.
- [x] Một vòng tạo, kiểm tra cục bộ, sửa đúng thành phần và đưa scene vào Godot khác. Kiểm chứng bằng lệnh thật.
- [x] Tiêu chí xem xét chất lượng AAA, quy tắc học từ lỗi, kiểm thử hồi quy và phiếu bàn giao có minh chứng.
- [x] Kiểm tra liên kết, đóng gói tài liệu sử dụng kèm tài nguyên và chạy theo tài liệu từ thư mục gốc trong phiên PowerShell mới.

## Học từ lần thử đầu vào ảnh
- [x] Lưu lỗi tái hiện từ ảnh sói và ảnh người. Giữ nguyên scene và công thức làm đối chứng, không đưa các ảnh này vào tập huấn luyện.
- [x] Kiểm tra mặt nạ và lớp nhãn còn thiếu. Thử sửa ở bản sao cục bộ bằng dữ liệu tổng hợp Godot.
- [ ] So sánh các mẫu có sẵn, biến thể khác và bộ ảnh độc lập. Chỉ đưa cách sửa vào nguồn khi nhận ra sói, không gán nhầm người thành sói và không làm giảm các phép thử hiện có.
- [ ] Kiểm tra lại hướng dẫn, ứng dụng và gói độc lập nếu có thay đổi. Ghi rõ giới hạn còn lại.

## Rà soát trước khi bàn giao
- [x] Xác định đường đi chung của ảnh trong giao diện, dòng lệnh, danh mục và mô hình đã huấn luyện. Kiểm tra tệp rỗng, ảnh nền phức tạp, nhãn mới và trang phục dùng chung giữa nhiều loại nhân vật.
- [ ] Rà lại cách chia tập dữ liệu, xử lý nhãn cũ, công thức thử, ngưỡng kiểm tra và phạm vi phát hành.
- [ ] Sửa các vấn đề có bằng chứng và kiểm chứng bằng ca ban đầu cùng các ca đối chứng.
- [ ] Chạy xác nhận cuối trên bản nguồn và bản phát hành, đối chiếu lại liên kết và báo cáo thực nghiệm.

