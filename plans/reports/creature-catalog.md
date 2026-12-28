# Danh mục sinh vật Thanh Mộc Lâm (15 quái & boss — Bản Polish v2)

Toàn bộ 15 vai được dựng mã nguồn trong `D:\3D Model Engine\characters\ink_*`, xuất sang `E:\ImmortalCultivation\game\Assets\creatures\` với chất liệu `ink-creature` (tô bóng thủy mặc 3 mảng + viền mực + phát sáng ngọc xanh) và đủ hoạt ảnh `stand`, `walk` (trừ con cắm rễ), `attack`, `spell`, `death`.

Bản polish v2: 3 thú bốn chân (`wolf`, `grove_guard`, `fox_spirit`) dựng bằng **SDF liền khối hữu cơ** (`open_edges = 0`), 12 hình nhân/quái dị/boss dựng bằng **`meshkit` v2 khép kín** (`open_edges = 0`, 10/15 có `folded = 0`), hoa văn thủy mặc dùng ảnh thật của Lục Thanh Hà (`mountain.png`, `bamboo.png`).

| Vai | Tên | Id | Hạng | Pipeline | Cao (m) | R Core | Thân/R (p80) | Tam giác | Open | Folded | Dung lượng |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `wolf` | Sói rừng | 114 | 1 | SDF + fit | 1.35 | 0.6 m | 0.95x | 8,320 | 0 | 16 | 1.77 MB |
| `grove_guard` | Gấu hộ lâm | 101 | 1 | SDF | 2.65 | 0.6 m | 1.82x | 8,506 | 0 | 0 | 1.80 MB |
| `brood` | Nhện rễ | 107 | 1 | meshkit v2 | 1.15 | 0.6 m | 1.90x | 5,800 | 0 | 0 | 0.33 MB |
| `bamboo_fighter` | Trúc đấu sĩ | 102 | 1 | meshkit v2 | 1.90 | 0.6 m | 0.44x | 11,984 | 0 | 5 | 0.69 MB |
| `bamboo_mage` | Trúc pháp sư | 103 | 1 | meshkit v2 | 2.00 | 0.6 m | 0.54x | 8,828 | 0 | 1 | 0.52 MB |
| `bamboo_sword` | Trúc kiếm khách | 104 | 1 | meshkit v2 | 2.00 | 0.6 m | 0.36x | 7,568 | 0 | 3 | 0.47 MB |
| `bamboo_elder` | Trúc lão | 105 | 1 | meshkit v2 | 1.70 | 0.6 m | 0.66x | 11,038 | 0 | 0 | 0.49 MB |
| `reed` | Tinh cỏ | 117 | 1 | meshkit v2 | 1.30 | 0.6 m | 0.44x | 5,160 | 0 | 0 | 0.23 MB |
| `seed` | Hạt / Nụ | 126 | 1 | meshkit v2 | 1.00 | 0.6 m | 0.62x | 3,688 | 0 | 0 | 0.19 MB |
| `fox_spirit` | Hồ ly | 501 | 2 | SDF | 2.50 | 1.2 m | 0.96x | 11,812 | 0 | 3 | 4.19 MB |
| `chaos_spirit` | Hỗn linh | 502 | 2 | meshkit v2 | 3.00 | 1.2 m | 1.07x | 4,304 | 0 | 0 | 0.28 MB |
| `stone_giant` | Thạch nhân | 512 | 2 | meshkit v2 | 3.60 | 1.2 m | 1.00x | 12,152 | 0 | 0 | 0.65 MB |
| `tree_king` | Vạn Niên Thụ Yêu | 701 | 3 | meshkit v2 | 6.00 | 2.0 m | 0.78x | 26,328 | 0 | 0 | 1.46 MB |
| `wood_god` | Mộc Thần | 701* | 3 | meshkit v2 | 5.80 | 2.0 m | 0.67x | 17,788 | 0 | 0 | 0.91 MB |
| `bone_matron` | Cốt Mẫu | 512* | 3 | meshkit v2 | 5.40 | 2.0 m | 0.50x | 16,904 | 0 | 0 | 0.83 MB |

## Kiểm chứng bằng ảnh
- Bảng tỉ lệ 15 con cạnh người chơi 2,15 m: `art/ink/library/creature/lineup-15.png`
- Bảng bóng đen 15 con ở 80 px: `plans/reports/silhouettes-80px.png`
- Bảng đối chiếu bán kính trúng đòn (vòng đỏ = R thật trong Core): `plans/reports/hit-radius-overlay.png`
- Ảnh xoay 3 góc + hoạt ảnh từng con: `props/out/ink_<vai>/next/sheet.jpg`.
- Ảnh thực tế trong game (v2): `plans/reports/ingame/`.
