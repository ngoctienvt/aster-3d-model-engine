# Aster Atelier · 3D Model Engine

Engine tạo nhân vật 3D, sinh vật và đạo cụ cho **Godot 4.8** (kèm trình xem anime bằng **Three.js**), thiết kế để cả người dùng và AI agent có thể tạo nhân vật từ mô tả văn bản, preset, công thức JSON hoặc ảnh tham khảo.

> Tài liệu chi tiết và quy trình cho AI agent: [AGENTS.md](AGENTS.md) · [docs/README.md](docs/README.md) · [docs/agent-guide.md](docs/agent-guide.md)

## Tính năng chính

- **Tạo & tùy biến nhân vật 3D (`forge/` + `godot/`)**: Hệ thống bộ phận lắp rời (`models/`), biến dạng hình thể theo tham số (chiều cao 60–225 cm, tỷ lệ, tuổi), nhiều phong cách đầu (cách điệu, **Anime**, bán hiện thực **Lian**, thú nhân, thủy mặc/tiên hiệp).
- **Biểu cảm & Shader chuyên biệt**: Shader toon/anime/ink-wash trong Godot (`godot/character/*.gdshader`), điều khiển biểu cảm và ánh mắt (`mix_expression`, `set_expression`), tự chớp mắt.
- **Thư viện chuyển động (`docs/motion.md`)**: 101+ động tác chuẩn chia sẻ chung bộ xương humanoid, hỗ trợ IK theo chiều dài chi và kiểm định tự động (`godot/agent/motion-audit.gd`).
- **Trình xem Anime Three.js (`three/`)**: Xem nhanh nhân vật anime và shader ngay trên trình duyệt.
- **Pipeline Sinh vật & Đạo cụ (`props/`)**: Sinh lưới bằng Python, fit theo design sheet, kiểm tra lỗi đo đạc và xuất GLB + bản đồ PBR/surface.

## Cấu trúc thư mục

| Thư mục | Vai trò |
|---|---|
| `godot/` | Project Godot 4.8: studio xem/thay đồ, runtime nhân vật, shader, CLI agent (`--catalog`, `--qa`, `--name`) và bộ test |
| `forge/` | Bộ sinh lưới/tóc/trang phục/animation Python (bao gồm anime, bán hiện thực, thủy mặc) |
| `models/` | Thư viện mảnh GLB đã dựng sẵn (đầu, tóc, trang phục, vũ khí, phụ kiện) |
| `props/` | Bộ sinh sinh vật & đạo cụ 3D (`creature/`, `recipes/`, `fit/`, `judge/`, `out/`) |
| `three/` | Trình xem & kiểm thử nhân vật anime bằng Three.js |
| `results/` | Các nhân vật mẫu đã xuất sẵn kèm `recipe.json`, scene và ảnh kiểm chứng |
| `recipes/` & `characters/` | Công thức nhân vật và bộ tài nguyên mẫu |
| `docs/` | Tài liệu hướng dẫn sử dụng, agent guide, chuyển động, sinh vật và quy trình cải tiến engine |
| `plans/` | Kế hoạch kỹ thuật và báo cáo kiểm chứng thực nghiệm |

## Bắt đầu nhanh (Dùng thử ngay)

### 1. Yêu cầu môi trường

- **Godot 4.8** (khuyến nghị bản console trên Windows để chạy CLI). Đặt biến môi trường `GODOT_48` trỏ tới tệp thực thi Godot 4.8.
- **Python 3.10+** (chỉ cần khi dựng lại lưới/animation trong `forge/` hoặc `props/`, dùng `numpy`, `scipy`, `pillow`).
- **Node.js 18+** (chỉ cần nếu muốn chạy trình xem `three/`).

### 2. Mở Studio xem & thay trang bị trong Godot 4.8

```powershell
# Đặt đường dẫn Godot 4.8 của máy bạn
$env:GODOT_48 = "C:\path\to\Godot_v4.8-stable_win64_console.exe"

# Mở Studio giao diện trực quan (chọn mẫu Sói tuyết, Ngọc Lan Anime, Lian...)
& $env:GODOT_48 --path godot

# Hoặc mở thẳng chế độ Anime
& $env:GODOT_48 --path godot -- --show anime
```

### 3. Tạo nhân vật bằng dòng lệnh (CLI)

```powershell
# Xem danh mục preset, trang bị, màu nhuộm và chuyển động
& $env:GODOT_48 --headless --path godot -- --catalog

# Kiểm tra nhanh (headless) từ mô tả văn bản
& $env:GODOT_48 --headless --path godot -- --qa thu-nghiem --text "Sói tuyết cao 176 cm, khăn quàng đỏ, dao găm"

# Xuất nhân vật (scene Godot 4.8 + recipe.json + ảnh) vào results/thu-nghiem/
& $env:GODOT_48 --path godot --resolution 900x1100 --audio-driver Dummy -- --name thu-nghiem --preset anime --seed 307
```

### 4. Chạy trình xem Three.js Anime (tùy chọn)

```powershell
cd three
npm install
npm run preview
```

## Tài liệu tham khảo

- [docs/README.md](docs/README.md) — Tổng quan mục tiêu, khả năng và giới hạn hiện tại
- [docs/agent-guide.md](docs/agent-guide.md) — Hướng dẫn đầy đủ các lệnh CLI, QA, đầu Anime, đầu Lian và xuất scene vào game
- [docs/motion.md](docs/motion.md) — Thư viện chuyển động, kiểm định và bake clip mới
- [docs/creatures.md](docs/creatures.md) — Quy trình tạo và đo kiểm sinh vật / quái vật
- [docs/improve-engine.md](docs/improve-engine.md) — Quy trình nâng cấp bộ sinh, dựng lại tài nguyên và đóng gói bản phát hành
