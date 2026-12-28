# Lục Thanh Hà, mẫu thử thủy mặc

- Preset `ink`: 12 món mới, cộng `jian` và `ink-sheath` để đổi khi rút kiếm. Cao 168 cm.
- Mã: `forge/ink_head.py`, `ink_hair.py`, `ink_robe.py`, `ink_props.py`, `ink_tex.py`; shader `inkwash.gdshader`, `ink-line.gdshader`.
- Dựng lại: `python forge/ink_tex.py`; `python forge/build.py --only <món>`; Godot `--script res://tools/bake_ink.gd -- maps <món>`; xem bằng `tools/ink_shots.gd`.
- Ảnh gốc: `art/ink/`. Sản phẩm: `results/luc-thanh-ha/`.

## Bản hiện tại (27/12/2026)
- Dáng khoảng 7,6 đầu, thắt lưng cao. Mặt vẽ lại từ `art/ink/face-anime.png`, tóc rẽ ngôi giữa, khối môi khớp nét vẽ.
- Họa tiết: `art/ink/gold-*.png` gộp thành hai tấm. `ink-mountain`: R núi mực, G gấu mây vàng, B gấm chìm. `ink-bamboo`: R trúc thêu, G sáu món kim loại chạm.
- Viền vàng là lưới thật; chắn kiếm, chuôi, khóa đai dựng từ đường bao của hình (`plate` trong `ink_props.py`).
- Đã vào game: `tools/export_game.gd`, 60.308 tam giác. Bản trước khi thêm họa tiết: `.build/before-ornament/`.

## Đã kiểm tra
- 6 bài test Godot: 0 lỗi (contact, dynamics, motion chạy trước lần sửa khối môi cuối). `forge/verify.py` đạt.
- Trong game: xem đứng, đánh quái, đánh boss. Chưa xem động tác chết.

## Còn lại
- Chưa đo FPS khi nhiều nhân vật thủy mặc cùng lúc. Váy bám xương đùi, chưa có vải động.
- Preset `ink` chưa có trong gói xuất độc lập `make-kit.py`.
