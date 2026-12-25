# Làm việc với Aster Atelier

Start with [the purpose and limits](docs/README.md). Use the [agent guide](docs/agent-guide.md) for a character the [creature guide](docs/creatures.md) for animals and monsters, and the [improvement guide](docs/improve-engine.md) for a reusable fix. These instructions apply to this source workspace.

- Nhận một ảnh hoặc mô tả. Ghi ngắn điều phải giữ, phần bị khuất và tiêu chí xem ở khoảng cách chơi. Chỉ hỏi khi thiếu một quyết định quan trọng. Tra `--catalog` của đúng bản chạy, nhất là `image_labels` khi dùng ảnh.
- Trước khi sửa, tìm đúng tên bộ phận hoặc triệu chứng trong `plans/reports/`. Tái hiện bằng công thức của ca gần nhất. Báo cáo cũ chỉ là bằng chứng của lần chạy đó.
- Theo [vòng tạo và kiểm tra](docs/agent-guide.md). Dùng tên riêng, giữ bản gốc. Đo headless trước, xem ảnh nhỏ đúng vùng khi cần. Đọc `report.json` của lượt vừa chạy. Không dùng ảnh cũ để chứng minh lượt mới thành công.
- Chỉnh riêng một nhân vật trong bản sao công thức. Với lỗi lặp lại hoặc thiếu khả năng chung trong phạm vi việc được giao, sửa tại nguồn theo [quy trình cải tiến](docs/improve-engine.md). Không vá trực tiếp GLB, tài nguyên đã bake hay scene đã xuất. Không dựng lại thư viện chỉ để phối đồ.
- Mỗi sửa đổi dùng chung phải có ca tái hiện, đối chứng trên nhân vật khác, kiểm tra hồi quy và kết quả trước/sau. Lưu phát hiện hữu ích vào `plans/reports/` theo mẫu trong hướng dẫn. Cập nhật đúng tài liệu nếu cách dùng thay đổi. Tôn trọng yêu cầu chỉ đánh giá hoặc chỉ tạo model.
- Bàn giao scene, công thức, tài nguyên cùng phiên bản, bằng chứng Godot 4.8 và điểm còn yếu. Phân biệt kết quả đo, cảm nhận mỹ thuật và phần chưa thử. Chỉ gọi đạt chất lượng AAA khi có bằng chứng trên máy đích và duyệt mỹ thuật.
- Phát triển engine qua từng nhân vật độc bản: hoàn thiện nhân vật trước; thiếu cách tạo hình thì được làm thêm, đủ dùng là dừng; tách phần chung khỏi chi tiết riêng; mọi nâng cấp có trước, sau và kiểm tra model cũ; để lại kiến thức trong tài liệu.
- Nhận xét lỗi bằng phiếu: ở đâu, cần gì, đang thấy gì, sửa ở đâu. Không dùng "đẹp", "xấu", "AAA" khi không kèm số đo hoặc vùng ảnh.
