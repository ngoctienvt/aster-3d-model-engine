# Gói nhân vật Cultivation Together

Khi đóng gói `disciple_carpenter`, `disciple_healer`, `disciple_scholar`, bộ xuất tạo bó gỗ, hồ lô hoặc thư cuộn theo ID trên rig. Giữ `Profession` khi đổi tóc. Giao thêm `characters/variants.json`, `characters/appearance/` và `cultivation-appearance.gd` dưới tên `characters/appearance.gd`. Gọi `apply_variant(actor, seed_value, sex)` trên script này sau khi tạo mỗi LOD, với `male` hoặc `female`. Dùng 12 seed liên tiếp để không lặp trong nhóm 12. Khi export game, thêm JSON và các mesh `.res` tải động vào bộ lọc tài nguyên.

Từ gốc engine, dựng near và far theo mục Scene nhẹ trong docs/agent-guide.md. Chạy Godot 4.8 qua build-slot.py với `--headless --path godot --script res://tools/cultivation-package.gd -- <thư-mục-LOD-tuyệt-đối> disciple_herbalist`. Chỉ dùng nguồn tin cậy từ exporter cùng phiên bản, cùng rig và bind. Đầu ra: `godot/assets/cultivation-together/characters/`. Giao cả shared và thư mục ID, không giao file uid của editor. Không trộn các phiên bản shared.

Trong project trống, chép characters vào assets/cultivation-together/. Chạy qua build-slot.py với `--path <project> --resolution 1920x1080 --audio-driver Dummy --script <đường-dẫn-tuyệt-đối-tới-cultivation-package-test.gd> -- <thư-mục-ảnh-có-sẵn>`. Dùng `--headless` để chỉ đo rig và chuyển động. Test dành riêng cho Thanh Trúc.

Chọn near.scn hoặc far.scn khi instantiate. `lod` ghi nhận mức đã chọn, không thay lưới khi gán. Gán `phong_color` trên node gốc; gọi `get_node("Motion").play("Idle")` hoặc `play("Walk")`. Mỗi instance có pose và vật liệu riêng, dùng chung định nghĩa Rig, bind, clip và texture tối đa 512 px.

Để kiểm một nghề khác, truyền sau `--` lần lượt thư mục ảnh, thư mục nhà mẫu (chuỗi rỗng nếu bỏ qua), ID như `disciple_smith`. Kiểm lại mọi nghề sau khi ghép `shared/`. Profile nhẹ thu mắt trên UV đầu mực, mở rộng giỏ lá và kiếm chéo, ưu tiên cổ và tay áo vải ở far. Dùng cùng Height, Legs và Cranium cho các scene chung rig.
