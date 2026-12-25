# Bước 3. Khuôn loài, xương và hoạt ảnh có sẵn

**Kết quả.** Loài mới bắt đầu từ khuôn gần nhất với xương và chuyển động đã có, không viết từ đầu.

## Việc làm

- [ ] Hỏi người dùng rồi tải Mesh2Motion: cáo, ngựa, chim, rồng. Lưu giấy phép.
- [ ] Bốn khuôn thân: bốn chân, hai chân, có cánh, bò trườn. Mỗi khuôn gồm sơ đồ bộ phận, tên xương, giới hạn khớp.
- [ ] `props/motion/retarget.py`: chuyển clip sang xương của loài theo hướng xương và tỉ lệ chân, rồi khóa bàn chân bằng `two_bone` sẵn có trong `rig.py`. Giữ clip viết tay hiện tại làm đối chứng.
- [ ] Biểu cảm dùng chung cho thú: mí trên, mí dưới, lông mày, khóe miệng, đồng tử. Cảm xúc: thường, giận, đau, vui. Đây là điểm yếu đã nêu của con hổ.
- [ ] Hoạt ảnh người: tải Quaternius bản miễn phí sau khi hỏi, chuyển sang xương trong `forge/rig.py`.
- [ ] Thử `SpringBoneSimulator3D` cho tai, bờm, đuôi. Giữ cách bake hiện tại nếu không hơn về rung và độ trễ.
- [ ] Đề thử: một loài có cánh.

## Đạt khi

- Loài có cánh dùng khuôn, không thêm mã lõi, đủ đứng, đi, bay, tấn công, trúng đòn.
- Bàn chân trụ trượt ≤ 8 mm trên thú, ≤ 10 mm trên người, không khớp nào vượt giới hạn.
- 12 clip người chạy với 3 bộ đồ, phần xuyên đồ ≤ 5 mm ở mốc đo.
- So cặp giấu tên với clip viết tay: clip chuyển sang phải được chọn ở ít nhất 3 trên 5 động tác, nếu không giữ clip cũ.
- Khi gầm, góc lông mày và độ mở mí khác tư thế thường theo số đo trong phiếu.
