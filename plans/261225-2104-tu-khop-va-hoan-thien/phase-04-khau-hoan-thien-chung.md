# Bước 4. Khâu hoàn thiện chung

**Kết quả.** Nhân vật, đồ vật và thú đi qua một khâu duy nhất, ra lưới nhẹ, UV, màu, normal, roughness và LOD.

## Hiện trạng

Đồ vật có đủ bản đồ bề mặt. Thú chỉ có màu. Các mảnh nhân vật đã kiểm tra không có UV hay ảnh, và con sói nhân vật nặng 148.138 tam giác.

## Việc làm

- [ ] `props/finish/`: gom từ `props/forge.py`, `props/creature/retopo.py`, `finish.py`. Đầu vào là lưới dày, vùng chất liệu, xương. Đầu ra là GLB và `report.json`.
- [ ] So AutoRemesher với QuadriFlow trên hổ, một bộ giáp, một đầu người. Đo số tam giác, đối xứng, biến dạng khi gập khớp, thời gian. Chọn một bộ cho mỗi nhóm.
- [x] Thú: normal và độ nhám lấy trực tiếp từ trường khoảng cách, không cần Cycles.
- [ ] Người và đồ vật: bake normal và bóng khe từ lưới dày. Đã thử trên 12 món, chưa đưa vào tủ đồ, không thấy nhanh hơn, xem [báo cáo](../reports/261225-bake-do-vai.md).
- [ ] Thư viện chất liệu: da, vải thô, lụa, da thuộc, kim loại, lông, sừng, ngọc. Mỗi loại có dải nhám, kim loại, độ rộng vệt sáng. Lấy chi tiết nhỏ từ ảnh CC0, giảm cường độ theo phong cách.
- [ ] Một shader chung cho thú và người, gộp `creature.gdshader` với `toon.gdshader`. Thêm đuôi phát sáng, phản xạ kim loại, vệt sáng tóc.
- [x] (Một mảnh thử, tính lại bằng luật của bộ sinh) Truyền trọng số xương và các biến dạng dáng từ mảnh cũ sang lưới nhẹ. Đây là phần khó nhất, thử với một mảnh trước.
- [ ] LOD và gộp vật liệu để giảm 43 lệnh vẽ mỗi nhân vật.

## Đạt khi

- Một bộ giáp hiện có giảm ≥ 60% tam giác, lệch hình bóng ≤ 1%, và được người dùng chọn khi so cặp giấu tên.
- Bốn chất liệu cạnh nhau có dải nhám và độ rộng vệt sáng tách biệt trong số đo.
- Mọi phép thử cũ vẫn đạt: trang bị 2.221, chuyển động phụ 8.838, QA 48, tầm vóc.
- Sói nhân vật ≤ 60.000 tam giác và ≤ 20 lệnh vẽ ở lưới gần.

**Dừng nếu** biến dạng dáng không truyền được: giữ lưới cũ, chỉ thêm UV và bản đồ bề mặt.
