# 1A · Đồng bộ từng đợt

- Trước: `--only ct_well` rồi `--only ct_stove,ct_store` còn 2 mục dù đủ 3 GLB.
- Sau: `--merge --budget-mb 120` cho 1 rồi 3 mục, 1267416 byte, SHA-256 khớp. Mặc định không gộp. Ngân sách chỉ tính GLB trong manifest.
- Dựng ba mẫu qua build-slot rồi chạy `python props/tests/test_sync_environment.py -v`: kiểm thay ID, bỏ file đã mất, vượt tổng và mặc định. `check-asset-list.py` PASS cả ba. ice-cathedral: 23 GLB, 12.86 MiB; HEAD và bản sửa khớp trừ generatedAt (đọc đầu vào gốc, ghi trong _tmp).
- Godot 4.8, 6/6 góc có/không mái không cháy sáng. `runs/1A/samples.png` và `runs/1A/reference.png`: không thấy đổi dáng hay màu rõ sau đồng bộ. Cỏ thưa hơn mẫu vẽ, dành cho 1D. Chưa kiểm 8 hướng/zoom bằng cảnh 1C.
