---
phase: 8
title: "LOD tự động và chi phí trong game"
status: pending
priority: P2
dependencies: [7]
---

# LOD tự động và chi phí trong game

## Thực hiện

1. Dùng three/inspect-hair-r4.mjs và report.json đo riêng chi phí shader, hình học và spring. So R4 với bản mới trước giảm lưới. Cùng GPU, viewport, DPR, ánh sáng, pose, camera. Đo cận, toàn thân, 158 px và cảnh nhiều nhân vật. Ghi số lượng thật.
2. Tạo cấp gần giữ hình, cấp vừa giảm vòng ở đoạn thẳng theo sai số chiếu, cấp xa loại lọn phụ khuất và giảm vân. Bảo vệ ngôi, lọn dẫn, điểm buộc, đường bao, màu ngọn, UV, trục sáng, bind và trọng số. Tính lại AO nếu cần. Không nhân đôi thân hoặc rig.
3. Chọn cấp theo chiều cao nhân vật trên màn hình. Đo để đặt ngưỡng, dùng hai ngưỡng vào/ra tránh nhảy cấp. Không tính spring hai lần, đồng bộ pose khi đổi cấp. Có chế độ ép cấp để QA. Giữ GLB cơ sở độc lập. Kiểm offline không fetch ngoài và chi phí tải nếu đóng gói thêm mesh.
4. Làm nóng 60 khung, đo ít nhất 180 khung × 3 lượt xen kẽ mỗi cấu hình. Báo median và p95 CPU/GPU, timer disjoint, bộ nhớ, GLB, draw calls và tam giác thực vẽ. Không suy thời gian GPU từ FPS. Nếu thiết bị thiếu timer ghi chưa đo.
5. Ngưỡng thử đề xuất tại 158 px giảm ≥30% tam giác tóc, sai lệch biên p95 ≤1 px so cấp gần, không thêm draw call ổn định. Tại cận cảnh p95 GPU tăng ≤15% so R4 đo lại. Kiểm sai số khi camera tiến/lùi và quay. Ngân sách game đích chưa chốt.

## Qua bước khi

- [ ] Có ảnh, số đo, test chuyển cấp, nạp/tháo nhiều lần và chạy lại kiểm chuyển động trên các cấp giao. Không tăng bộ nhớ không giới hạn.
- [ ] Chỉ bật tự động mặc định khi lợi ích vượt nhiễu đo và qua kiểm ảnh. Nếu không, giữ opt-in, công khai chi phí và tiêu chí chưa đạt. Không tuyên bố đạt mobile từ máy phát triển.
