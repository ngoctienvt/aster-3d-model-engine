---
phase: 7
title: "Dựng sạch, kiểm thử và bàn giao duyệt"
status: done
priority: P1
dependencies: [6]
---

# Dựng sạch, kiểm thử và bàn giao duyệt

## Tái dựng độc lập

Dùng tên đầu ra mới, ví dụ van-tuoc-r4 nếu chưa tồn tại. Chạy lệnh dựng thật đã bổ sung ở bước 3 với cards và preset được chọn. Dựng lại lần hai bằng tên khác từ tài sản bàn giao, không dùng dữ liệu trong .build. So kết quả giải mã, giải thích khác biệt hash nếu có. Thay $name bên dưới bằng tên đã dựng, dừng và ghi lỗi khi mã thoát khác 0.

```powershell
py -B forge/check-hairdeck.py
py -B forge/check-design.py
py -B forge/check-portrait.py
npm --prefix three test
node three/review.mjs $name v1
py -B forge/check-hair-contact.py $name
node three/preview.mjs $name v1
node three/check-viewer.mjs $name
```

Chạy thêm công cụ đo và test mới ở bước 1–6. Nếu review đã tạo ảnh và công cụ từ chối ghi đè, dùng lượt mới. Đọc report.json, validation.json, hair-review.json và hair-contact.json của chính bản giao. Mở viewer offline, kiểm tải xuống và nạp lại, so GLB tải với bản chọn. Kiểm profile nhẹ nếu có. GLB tiêu chuẩn có thể hiển thị khác khi thiếu shader Aster, nêu rõ runtime cần dùng.

## Gói bàn giao

- [ ] characters/<tên>/v1 có recipe, cards, thông số vật liệu, nguồn và phiên bản. results/<tên>/v1 có character.glb, manifest, báo cáo và ảnh. results/<tên>/viewer.html chạy offline. Validator 0 lỗi, 0 cảnh báo. Không đưa checkpoint AI vào game.
- [ ] Ảnh concept/R3/R4 cùng góc và tỷ lệ đầu, đủ búi, crop trán, mai, đuôi. Ảnh A/B/C/D, bảng bật tắt chất liệu, đèn, góc sau, 158 px và đoạn xem chuyển động. Nhãn lấy từ dữ liệu thật. Đính kèm ảnh nhỏ bốn góc và JSON ngắn cho agent kế tiếp.
- [ ] Cập nhật docs/hairdeck.md và catalog với lệnh đã chạy cho cả Vân Tước và nhân vật khác. Ghi cách thay preset, màu, khóa và tái dùng. Ghi cách quay lại bằng chọn recipe R3 và viewer R3, không khôi phục toàn file Git.
- [ ] Lập phiếu trong plans/reports theo docs/improve-engine.md. Ghi tên bản, hash, môi trường, lệnh tạo, test, log, chi phí, lỗi còn lại, phần chỉnh tay và phần tự động. So lại git status, không commit nếu chưa được yêu cầu.

## Quyết định duyệt

Đánh dấu riêng từng mục đạt, chưa đạt hoặc chưa đo. Thiếu bằng chứng thì giữ bước liên quan mở. Khi kỹ thuật đạt, gửi người dùng ảnh và viewer để duyệt đường ngôi, mái, mai, đuôi, chất liệu và chuyển động. Chỉ người dùng chốt mỹ thuật. Không dùng IoU, số test hoặc điểm tự chấm thay quyết định này.
