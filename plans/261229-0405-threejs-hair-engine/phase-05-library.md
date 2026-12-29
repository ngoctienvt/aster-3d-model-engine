---
phase: 5
title: "Thư viện kiểu tóc và quy trình ít thao tác"
status: pending
priority: P1
dependencies: [4]
---

# Thư viện kiểu tóc và quy trình ít thao tác

## Hợp đồng đề xuất

Dùng catalog hiện có làm nơi tra duy nhất. Tách template kiểu tóc, material v1, cấu hình chuyển động và thiết lập riêng nhân vật. Mọi tên trường mới bên dưới chỉ là đề xuất. Kiểm xung đột trước khi triển khai.

```json
{"hair_style":{"version":1,"template":"high-ponytail","parting":-0.2,"hairline":"natural","clumpDensity":0.75,"softness":0.65,"sidelockCurve":0.45,"flyaways":0.1,"physics":"long-hair"}}
```

1. Đăng ký template từ nguồn được phép dùng, có ID, phiên bản, hash, chiều dài, kiểu ngôi, điểm buộc, ảnh nhỏ, miền tham số, yêu cầu rig, nguồn và quyền tái dùng. Loại tài sản chỉ được tham khảo khỏi catalog phát hành. Không đưa ca kín vào thư viện trước khi chấm.
2. Dùng kho mẫu nội bộ theo ID. Kiểm đường dẫn nằm trong thư mục cho phép, hash, kích thước, số lọn, số điểm và dữ liệu hữu hạn khi nhập. Không thực thi script từ gói mẫu. Dùng lại kiểm tra của hairdeck_source.py.
3. Hỗ trợ chọn kiểu theo ID hoặc đề xuất theo mô tả, hình dáng, độ dài, ngôi và vị trí buộc. Nếu không có kiểu phù hợp, báo rõ và chuyển sang lấy lọn từ ảnh khi được phép. Không gán tóc buộc cao cho yêu cầu tóc thả. Giữ nguyên nguồn chỉ định tường minh.
4. Công bố đơn vị và giới hạn qua --catalog. Ngôi chuẩn hóa theo bề ngang đầu trong [-1,1], hệ số tạo hình trong [0,1]. Phân biệt giá trị 0 với bỏ trống. Mở rộng --set và cơ chế khóa hiện có. Lưu bản đã giải quyết cùng lọn trong recipe, không phụ thuộc thư viện thay đổi sau này.
5. Cho phép ghép mái và đuôi khi điểm gắn và vùng phủ tương thích. Kiểm lỗ da đầu, chồng điểm buộc, màu và trọng số, từ chối tổ hợp lỗi kèm lý do. Tách schema kiểu khỏi shader và GLB runtime.

## Qua bước khi

- [ ] Dùng một lệnh chọn kiểu cho đầu mới, một lệnh chỉnh vùng. Thử tải lại sau khi đổi phiên bản template, khóa, đổi màu, kiểu không tương thích, lỗi đầu vào và template thiếu. Không gọi AI khi dùng lại.
- [ ] Có ví dụ chạy thật cho API mới và cách quay về --hairdeck với JSON cũ. Agent không cần chỉnh chỉ số lọn hoặc GLSL.
