# Kho món ghép nhân vật thủy mặc (Ink Catalog)

Cập nhật: 27/12/2026. Tất cả món Đợt 1 và Đợt 2 theo bảng 5.8 của `E:\ImmortalCultivation\plans\261227-0334-nhan-vat-mo-dun\plan.md`.

## Tổng hợp số lượng

| Loại | Đợt 1 (yêu cầu / đã nộp) | Cả hai đợt (yêu cầu / đã nộp) | Nguồn / Mã sinh |
|---|---|---|---|
| Mắt | 10 / 10 | 16 / 16 | `art/ink/library/face/*.png` → `art/ink/layers/eyes/*.png` + `*-iris.png` |
| Lông mày | 8 / 8 | 12 / 12 | `art/ink/library/face/*.png` → `art/ink/layers/brows/*.png` |
| Mũi | 4 / 4 | 6 / 6 | `art/ink/library/face/*.png` → `art/ink/layers/nose/*.png` + `NOSE_RELIEF` |
| Môi | 8 / 8 | 11 / 11 | `art/ink/library/face/*.png` → `art/ink/layers/mouth/*.png` |
| Khuôn mặt / Tuổi | 8 / 8 và 4 / 4 | 8 / 8 và 4 / 4 | `forge/ink_catalog.py`, `godot/character/ink_recipe.gd`, `forge/ink_face_mix.py` |
| Dấu hiệu | 17 / 17 | 34 / 34 | 28 lớp 2D (`ink_face_mix.py`) + 6 lưới 3D (`ink_facewear.py`, `ink_wave2.py`) |
| Mái tóc | 8 / 8 | 10 / 10 | `ink_hair.py`, `ink_hair_lib.py`, `ink_wave2.py` |
| Thân tóc | 12 / 12 | 20 / 20 | `ink_hair.py`, `ink_hair_lib.py`, `ink_wave2.py` |
| Râu | 4 / 4 | 6 / 6 | `ink_facewear.py`, `ink_wave2.py` |
| Trang sức tóc | 5 / 5 | 8 / 8 | `ink_hair.py`, `ink_facewear.py`, `ink_wave2.py` |
| Dáng người | 9 / 9 | 9 / 9 | `forge/ink_catalog.py`, `godot/character/ink_recipe.gd` |
| Bộ áo / Bảng màu / Họa tiết | 8 / 8 / 8 | 14 / 8 / 8 | `ink_robe.py`, `ink_outfits.py`, `ink_recipe.gd` |
| Vũ khí & đạo cụ | 10 / 10 | 12 / 12 | `ink_props.py`, `ink_props_lib.py` |

## 1. Mặt: Mắt (16), Mày (12), Mũi (6), Môi (11)

Tất cả ảnh gốc chuẩn hóa về lưới 1254 × 1254 (`FACE_MID=632, EYE=(446,584), CHIN=1163`). Bảng tổng hợp ảnh nguồn: `logs/phaseD/wave1-faces-source.png` (10 mặt đợt 1), `logs/phaseH/wave2-faces-source.png` (6 mặt đợt 2).

| Id ảnh nguồn | Prompt | Lớp cắt ra | Đợt | Ghi chú |
|---|---|---|---|---|
| `art/ink/face-anime.png` | Mẫu gốc nữ (Lục Thanh Hà) | `skin/female-base`, `eyes/hanh`, `brows/la-lieu`, `nose/nho`, `mouth/cuoi-nhe` | 1 | Giữ nguyên pixel chuẩn Lục Thanh Hà |
| `art/ink/library/face/phuong.png` | `phuong.txt` | `eyes/phuong`, `brows/mong-cong`, `mouth/trai-tim` | 1 | Đạt bộ lọc: đối xứng, nét sạch |
| `art/ink/library/face/tron.png` | `tron.txt` | `eyes/tron`, `brows/cup-hien`, `mouth/day` | 1 | Đạt bộ lọc |
| `art/ink/library/face/dao-hoa.png` | `dao-hoa.txt` | `eyes/dao-hoa`, `brows/ngang`, `mouth/nhech-mep` | 1 | Đạt bộ lọc |
| `art/ink/library/face/lanh.png` | `lanh.txt` | `eyes/lanh`, `brows/xech-du`, `mouth/mim` | 1 | Đạt bộ lọc |
| `art/ink/library/face/male-base.png` | `male-base.txt` | `skin/male-base`, `eyes/m-phuong`, `brows/kiem`, `nose/thang`, `mouth/mong` | 1 | Ảnh gốc nam chuẩn |
| `art/ink/library/face/m-kiem.png` | `m-kiem.txt` | `eyes/m-kiem`, `nose/cao-goc`, `mouth/cup` | 1 | Đạt bộ lọc |
| `art/ink/library/face/m-hien.png` | `m-hien.txt` | `eyes/m-hien`, `nose/to-bet` | 1 | Đạt bộ lọc |
| `art/ink/library/face/m-sau.png` | `m-sau.txt` | `eyes/m-sau`, `brows/ram`, `mouth/gia` | 1 | Đạt bộ lọc |
| `art/ink/library/face/m-du.png` | `m-du.txt` | `eyes/m-du`, `brows/bac-dai` | 1 | Đạt bộ lọc |
| `art/ink/library/face/buon.png` | `buon.txt` | `eyes/buon`, `brows/cham`, `mouth/son-sam` | 2 | Đạt bộ lọc (Cốt Nương dùng `son-sam`) |
| `art/ink/library/face/ho-ly.png` | `ho-ly.txt` | `eyes/ho-ly`, `brows/khong-may`, `mouth/son-chia` | 2 | Đạt bộ lọc |
| `art/ink/library/face/mot-mi.png` | `mot-mi.txt` | `eyes/mot-mi`, `mouth/cuoi-rong` | 2 | Đạt bộ lọc |
| `art/ink/library/face/m-lim-dim.png` | `m-lim-dim.txt` | `eyes/m-lim-dim`, `brows/dut`, `nose/khoam` | 2 | Đạt bộ lọc |
| `art/ink/library/face/m-cuoi.png` | `m-cuoi.txt` | `eyes/m-cuoi`, `nose/gay-lech` | 2 | Đạt bộ lọc (A Thiết dùng `gay-lech`) |
| `art/ink/library/face/m-mu.png` | `m-mu.txt` | `eyes/m-mu`, `brows/noi-lien` | 2 | Đạt bộ lọc (Bạch Quái dùng `m-mu`) |

## 2. Khuôn mặt (8), Tuổi (4), Dấu hiệu (34)

- **Khuôn mặt (8):** `trai-xoan`, `v-line`, `tron`, `vuong`, `dai`, `goc-canh`, `hop-ma`, `bau` (núm `Jaw`, `Cheeks`, `Chin`).
- **Tuổi (4):** `0` thiếu niên (má hồng nhẹ), `1` thanh niên, `2` trung niên (rãnh cười, bọng mắt nhẹ), `3` lão niên (nếp nhăn trán, đuôi mắt, rãnh sâu).
- **Dấu hiệu 2D (28 — hỗ trợ `side: left|right|both` và đổi màu):**
  - Đợt 1 (15): `seo-mat`, `seo-ma`, `seo-may`, `seo-moi`, `ruoi-mat`, `ruoi-moi`, `ruoi-ma`, `ruoi-tran`, `tan-nhang`, `nep-tran`, `bot-do`, `hoa-dien`, `chu-sa`, `dang-huyet`, `ke-mat-do`.
  - Đợt 2 (13): `seo-chu-thap`, `seo-co`, `bong-nua-mat`, `seo-khau`, `ruoi-cam`, `ruoi-co`, `tai-nhot`, `quang-tham`, `ran-da`, `ngu-hanh`, `long-van`, `phu-chu`, `le-den`.
- **Dấu hiệu 3D (6 lưới):**
  - Đợt 1 (2): `ink-mask-bit-mat`, `ink-mask-khan-che`.
  - Đợt 2 (4): `ink-mask-mat-na-go`, `ink-mask-mat-na-ban`, `ink-mask-non-la`, `ink-mask-man-che`.

## 3. Tóc tách hai nửa, Râu và Trang sức tóc

Mọi `ink-fringe-*` và `ink-hair-*` neo chung đường chân tóc `hairline(a)`. Đã kiểm tra tự động đủ 89 cặp đợt 1 trong `ink_qa_sheets.gd`.

- **Mái đợt 1 (8):** `re-ngoi`, `mai-thua`, `mai-bang`, `lech-trai`, `vuot-nguoc`, `hai-loc-dai`, `ruoi-tre`, `khong`.
- **Mái đợt 2 (2):** `mai-cheo-che-mat`, `mai-ngan-lom-chom`.
- **Thân tóc đợt 1 (12):** `duoi-ngua`, `xoa-dai`, `nua-bui`, `bui-doi`, `bui-cao-tram`, `tet-lech`, `quan-xoa`, `bui-nho`, `duoi-ngua-nam`, `xoa-roi`, `ngan-ram`, `troc`.
- **Thân tóc đợt 2 (8):** `bui-ban-nguyet`, `hai-duoi`, `tet-doi`, `bui-gia`, `bac-dai`, `toc-xoan`, `cat-ngang-vai`, `bom-ngua`.
- **Râu (4 + 2):** `ria-mong`, `ba-chom-dai`, `quai-non`, `de` | `bac-dai`, `lom-chom`.
- **Trang sức tóc (5 + 3):** `day-buoc` (`ink-ribbon`), `quan-vang`, `tram-ngoc`, `tram-xuong`, `khan-dau` | `hoa-cai`, `vong-tran`, `sung-go`.
- **Màu tóc (8 + 4 lọn):** `den-muc`, `nau-sam`, `nau-do`, `xam`, `bac`, `trang`, `do-huyet`, `xanh-reu`; `streak`: `bac-thai-duong`, `lon-do`, `lon-bac`, `lon-trang`.

## 4. Dáng người (9), Trang phục (14), Bảng màu (8), Đạo cụ (12)

- **Dáng (9):** `nu-chuan`, `nu-manh`, `nu-khoe`, `nam-chuan`, `nam-cao-gay`, `nam-luc-luong`, `map-lun`, `gia-cong`, `thieu-nien`.
- **Trang phục đợt 1 (8):** `kiem-khach`, `dao-bao`, `tong-mon`, `vo-phuc`, `dan-lang`, `ca-sa`, `ma-giao`, `suon-xam`.
- **Trang phục đợt 2 (6):** `tho-san`, `sat-thu`, `thuong-nhan`, `duoc-su`, `giap-nhe`, `quy-toc`.
- **Bảng màu (8):** `muc-vang`, `thanh-moc`, `huyet-dang`, `dat-nau`, `trang-lam`, `tim-khoi`, `xam-tro`, `cam-dat`.
- **Họa tiết (8):** `truc`, `may`, `song`, `hoa-mai`, `day-leo`, `hac`, `la-cay`, `tron`.
- **Vũ khí & đạo cụ (12):** `jian`, `ink-scabbard`, `ink-sheath`, `ink-gourd`, `ink-wooden-sword`, `ink-dao`, `ink-spear`, `ink-staff`, `ink-fan`, `ink-umbrella`, `ink-chain`, `ink-herb-basket`, `ink-bow`, `ink-beads`.

## 5. Công thức nhân vật game (41 file trong `recipes/ink/`)

- **4 người chơi:** `player-1` .. `player-4`.
- **25 NPC có tên:** kiểm tra chống trùng ≥ 4/7 đạt (`forge/ink_recipe_check.py`).
- **12 dân làng:** `dan-lang-01` .. `dan-lang-12` (chỉ dùng món đợt 1).
- **Lệch cốt truyện đã chỉnh theo `game/Content/own/people/thanh-moc-lam.json`:**
  - `a-thiet`: bảng kế hoạch ghi thương, cốt truyện ghi cầm đao của cha → đổi sang `ink-dao`.
  - `tong-khach`: bảng kế hoạch ghi quạt, cốt truyện ghi đâm thương thẳng → dùng `ink-spear` kèm `ink-fan` tay phụ.
