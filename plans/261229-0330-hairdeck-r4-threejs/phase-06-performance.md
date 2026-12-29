---
phase: 6
title: "Đo chi phí, giảm chi tiết và kiểm tra hồi quy"
status: done
priority: P1
dependencies: [5]
---

# Đo chi phí, giảm chi tiết và kiểm tra hồi quy

## So sánh công bằng

R3 có 46.528 tam giác tóc, GLB 10.858.100 byte, 12 draw calls theo report.json. Các số GPU cũ chỉ để tham khảo. Chưa có thiết bị tối thiểu và ngân sách game chính thức. Các ngưỡng dưới đây là mục tiêu đề xuất để chọn bản, ghi rõ mọi ngoại lệ.

1. So A/B/C/D trên cùng GPU, trình duyệt, WebGL2, độ phân giải 768×768, DPR cố định, cùng clip và camera. Tách face0, front và cỡ chơi 158 px. Làm nóng 60 khung, thu ít nhất 180 khung mỗi lượt, 3 lượt xen kẽ. Báo median và p95, tách CPU/GPU, loại mẫu disjoint, ghi rõ nếu thiếu timer GPU. Không lấy FPS có giới hạn đồng bộ làm thời gian GPU.
2. Ghi số tam giác mesh tóc và số tam giác renderer thực vẽ riêng, draw calls, kích thước GLB, texture sau giải nén, thời gian tải và biên dịch. Mục tiêu giữ 12 draw calls, tam giác tóc và dung lượng trong +10% R3, p95 GPU toàn nhân vật trong +15% mốc đo lại. Nếu vượt, đo lại từng hiệu ứng trước khi cắt chi tiết.
3. Thử profile nhẹ bằng giảm vân, số mẫu, gộp kênh và tắt truyền sáng ở xa. Chỉ thêm LOD hình học nếu đo cho thấy cần thiết. Khi đó giảm vòng ở đoạn thẳng trước, giữ ngôi, ngọn, đường bao, UV và skinning. Kiểm chuyển mức không bật hình khi zoom, chạy lại bước 5. Nếu không có lợi, giữ một lưới và báo số đo.
4. Đối chứng Liên từ nguồn đã lưu hoặc một kiểu HairDeck độc lập, một biến thể màu sáng, anime-bob và GLB R3 cũ. Trên mỗi mẫu so trước/sau của cùng kiểu. Đổi vật liệu độc lập, kiểm khóa mặt, lưu rồi tải lại, xác nhận không chạy AI. Kiểm shader thật qua viewer, mở nhiều nhân vật và đổi preset nhiều lần để phát hiện rò texture.

## Điều kiện đạt

- [ ] Có bảng thời gian, chi phí và ảnh cùng camera. Nếu vượt mục tiêu, giao cả lựa chọn nhẹ đã kiểm hoặc đánh dấu còn vướng hiệu năng. Không tự coi là đã đạt trên mobile.
- [ ] Mẫu ngoài HairDeck không đổi hình. Nhân vật thứ hai dùng được preset mà không chỉnh shader, không có màu ngọc hoặc chỉ số lọn riêng Vân Tước bị áp vào.
- [ ] Xác nhận dựng lại từ tên mới chỉ bằng tài sản đã lưu. Ghi thời gian, số vòng thử và lượng ảnh cần xem. Không ước đoán token như số đo thực.
