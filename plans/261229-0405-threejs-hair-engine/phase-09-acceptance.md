---
phase: 9
title: "Kiểm thử ca kín, hoàn thiện Vân Tước và bàn giao"
status: pending
priority: P1
dependencies: [8]
---

# Kiểm thử ca kín, hoàn thiện Vân Tước và bàn giao

## Chạy thử như agent mới

1. Đóng băng mã, preset và giới hạn vòng. Mở ca kín hai đuôi, chạy cả quy trình cũ và mới theo manifest. Lưu ảnh lượt đầu trước khi sửa, số lần inference, thời gian lạnh/ấm, số vòng tự động, ảnh cần xem và thao tác tay. Kiểm không đọc dữ liệu mẫu đích ngoài ảnh được cấp.
2. Tạo Vân Tước bằng tên mới và recipe riêng từ R4. Dùng điều khiển chung sửa ngôi, mai, dải sáng và đuôi. Nếu vẫn cần script riêng, lưu chênh lệch, lý do và số lọn đã can thiệp. Không tính vào chất lượng tự động. So hash giải mã mặt, 9 morph, thân, 80 xương và 3 clip gốc.
3. Lập bảng bốn kiểu với ba cột đầu ra gồm lượt đầu, tự chỉnh và sau sửa tay. Ẩn tên phiên bản khi so nếu có thể. Mỗi mục chấm 0 sai rõ, 1 cần chỉnh, 2 đạt ở cả cận và góc chơi. Năm mục là nhận diện theo concept, chân tóc/mái, phân lớp/ngọn, chất liệu và chuyển động. Mục thiếu bằng chứng ghi N/A và không quy đổi thành 10. Người dùng duyệt cuối.
4. Mục tiêu thử nghiệm ≥8/10 tự động mỗi kiểu, không mục 0, cả ba kiểu ngoài Vân Tước cải thiện hoặc giữ mức đã đạt với ít thao tác hơn. Báo từng ca, không dùng trung bình giấu ca lỗi. Bốn kiểu chưa chứng minh tỉ lệ thành công trên mọi ảnh. Nếu ca kín trượt, giữ báo cáo ban đầu và phân loại lỗi trước vòng mới.

## Chạy kiểm thử

```powershell
py -B forge/check-hairdeck.py
py -B forge/check-design.py
py -B forge/check-portrait.py
npm --prefix three test
node three/review.mjs $name v1
node three/preview.mjs $name v1
node three/check-viewer.mjs $name
```

Đặt $name bằng tên mới vừa dựng. Chỉ review một lần mỗi đầu ra. Chạy thêm test mới, đánh giá riêng từng mẫu và kiểm bước 7–8. Đọc report.json, validation.json, hair-eval.json và log đúng lượt. Kiểm validator 0 lỗi/cảnh báo, tải và mở lại offline. Dựng lại từ tài sản bàn giao dưới tên khác không dùng .build hay AI khi tái dùng.

## Gói giao

- [ ] Công thức, template, lọn, vật liệu, cấu hình chuyển động, manifest, GLB, viewer offline, ảnh bốn góc, crop lỗi, so concept và bảng chất lượng tham chiếu. Không sửa đầu ra cũ.
- [ ] Cập nhật docs/hairdeck.md, catalog và hướng dẫn agent bằng lệnh đã thử cho ảnh, dùng lại, đổi vùng, đổi preset và rollback theo recipe cũ. Lưu phiếu trong plans/reports theo docs/improve-engine.md.
- [ ] Báo riêng kỹ thuật, mỹ thuật, dữ liệu chưa đo và giới hạn. Nếu trượt, ghi bước cần quay lại, giữ phiên bản đã đạt gần nhất, không tự duyệt thay người dùng.
