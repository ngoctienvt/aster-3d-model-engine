# Báo cáo hoàn thiện tóc HairDeck · Vân Tước R3 & Cải tiến lưới/shader dùng chung

**Trạng thái:** đã sửa và kiểm tra lại (kỹ thuật đạt; duyệt mỹ thuật chờ người dùng quyết định).  
**Ngày:** 2026-12-29  
**Kế hoạch nguồn:** [plan.md](../261229-0256-van-tuoc-hair-quality/plan.md)

## 1. Mục tiêu và điều kiện chơi

- Hoàn thiện mái tóc HairDeck cho **Vân Tước** (`van-tuoc-r3`) bám sát concept chân dung và đa góc, hướng tới mức phân lớp và phản sáng theo hướng sợi tóc kiểu Wuthering Waves trên Three.js (`Three.js r187`).
- **Giữ nguyên 100%** khuôn mặt (`anime`), morph biểu cảm, thân (`body`) và bộ xương 80 khớp (`rig`) đã duyệt ở R2. Bỏ trang phục, trâm cài, dây buộc đỏ, khuyên tai, đạo cụ và VFX.
- **Khả năng tái sử dụng:** mọi cải tiến lưới (`forge/hairdeck_mesh.py`) và phản sáng nhánh HairDeck (`three/anime-shader.js`) đều mang tính tổng quát cho mọi nhân vật HairDeck; tệp lọn `cards-r3.json` dùng trực tiếp với hệ số cắt mặc định `(1, 1, 1, 0)` không cần gọi AI inference.
- **Điều kiện đo:** Windows, NVIDIA GeForce RTX 3060 (ANGLE D3D11), viewport `768×768` (`review.mjs`) và `158 px` toàn thân (`game.png`), `144` khung mẫu (`Idle`, `Walk`, `Salute`). Chưa thử chuyển động chiến đấu hoặc thiết bị mobile; chưa có ngân sách game đích.

## 2. Đầu vào tái hiện được, phiên bản, lệnh và hash

- **Lọn gốc (R2 bất biến):** `characters/van-tuoc-r2/v1/assets/anime-hairdeck/cards.json` (`sha256=16745e3545355b6e6faa7b0a38a0cce4849e4a933f8ff1989bd1f2e3a6ad270f`, 85 lọn).
- **Script chỉnh hình theo nhóm (riêng Vân Tước):** `characters/van-tuoc/sculpt_hair.py` (nướng 1 lần hệ số R2 trước khi chỉnh tuyệt đối; khi dựng dùng hệ số đơn vị để không nhân đôi).
- **Lọn bàn giao (R3):** `characters/van-tuoc/cards-r3.json` (`sha256=6d6eadf9801d373d7e60fe7430162de9bc2d2254096db9bd2ad5f8507546c582`, 92 lọn).
- **Lệnh tái dựng bản giao `van-tuoc-r3`:**

```powershell
py -B characters/van-tuoc/sculpt_hair.py --stage p2c --out characters/van-tuoc/cards-r3.json
py -B characters/van-tuoc/build-model.py --name van-tuoc-r3 --hairdeck characters/van-tuoc/cards-r3.json --fringe-left 1.0 --fringe-right 1.0 --sidelocks 1.0 --clearance 0.0
node three/review.mjs van-tuoc-r3 v1
py -B .build/van-tuoc-hq/measure.py van-tuoc-r3
py -B forge/check-hair-contact.py van-tuoc-r3
node three/preview.mjs van-tuoc-r3 v1
node three/check-viewer.mjs van-tuoc-r3
```

- **Hash đầu ra `van-tuoc-r3`:**
  - `results/van-tuoc-r3/v1/character.glb`: `sha256=4a9cd47994be63606d51726f25c0c14a4b78c1da6289bbddcd6b590b023e0d23`, `10,858,100 bytes`.
  - Đối chiếu từng mesh giải mã với R2 (`ab3f069c...`): `anime=true`, `body=true`, `rig=true` (khớp từng byte ngoài lưới tóc).

## 3. Tham chiếu đã xem, vùng chưa thấy và giả định

- **Đã xem trực tiếp:** `characters/van-tuoc/portrait.png`, `concept.png`, `side.png`, `rear.png`, ảnh loại phụ kiện `.build/hairdeck-study/hair-portrait.png`, đối chứng R2 (`results/van-tuoc-r2/v1/hair-review.png`, `face0.png`, `hair90.png`, `hair180.png`, `side.png`, `rim.png`).
- **Vùng suy đoán/bù khuyết:** Vùng đỉnh đầu nhìn thẳng từ trên xuống, vùng tóc buộc sau tai phải bị trâm lông vàng che trong `portrait.png` và `side.png`, và độ rủ chi tiết các lọn mai phía sau cổ ở góc `±60°` (suy từ đường nối mượt giữa chính diện và góc nghiêng `90°`, bỏ trâm và dây đỏ theo yêu cầu).

## 4. Vấn đề, ảnh trước và nguyên nhân đã chứng minh

1. **Hình khối R2 (`results/van-tuoc-r2/v1/face0.png`, `hair90.png`, `hair180.png`, overlay `.build/van-tuoc-hq/van-tuoc-hair-base-overlay-clean.png`):**
   - Chân tóc trán gãy khúc do 19 lọn mái bị ép gốc về đường ngang `y=167.7, z=8.35` và 6 lọn đỉnh (`#12,#17,#26,#32,#53,#57`) kết thúc tù ngay giữa trán.
   - Bên phải ảnh phồng dư **`16,741 px`** (`right` sạch `0.4139`) do khối `fringe_right` phồng ra tới `x=+10.8 cm` (lọn `#2` gập `111.9°`), hai cặp mai đối xứng máy móc (`#74/#77`, `#75/#78`, `#76/#79`, `#83/#84`) và 4 lọn mai phải dày.
   - Hai lọn mai hai bên chĩa thẳng ra trước `+Z` tới `z=15–16 cm` ở góc nghiêng `90°`.
   - Đỉnh búi phồng thành 2 "tai" ngang rộng (`x=-7.6..+8.8`) do hệ số phình `x*=1.72` cũ.
2. **Lưới HairDeck dùng chung (`forge/hairdeck_mesh.py`):**
   - Tái hiện chính xác `255` tam giác lệch pháp tuyến trên R2 (`231` ở nắp do nắp chia sẻ pháp tuyến xuyên tâm với thành lọn + `24` ở thành của 6 lọn `#1,#2,#6,#16,#48,#65` do bản rộng vượt bán kính cong làm vòng liền kề tự gập ngược chiều `min_fold=-2.06`, cộng thêm sai lệch stencil 5 điểm ở đầu khúc cua). `212` cạnh hở hoàn toàn đến từ lớp da đầu `scalp` có chủ ý.
3. **Phản sáng HairDeck (`three/anime-shader.js`):**
   - `cardColor()` cũ dùng 1 dải sáng mờ (`0.18*gloss`), thiếu dịch tiếp tuyến theo sợi tóc (Kajiya-Kay 2 tầng), tách rãnh giữa lớp tóc yếu (`+10%`), và `rim` nhân với `lit` làm viền tóc ngược sáng gần như biến mất trong `rim.png`.

## 5. Sửa đổi theo nguồn và phạm vi hưởng lợi

- **Riêng Vân Tước (`characters/van-tuoc/sculpt_hair.py` → `cards-r3.json`):** Chỉnh theo nhóm chỉ số lọn có tên (`crown_forehead_tips`, `fringe_left_ai`, `fringe_left_hero`, `fringe_right_hero`, `fringe_right_bulge`, `cheek_horns_sym`, `sidelock_left_all`, `sidelock_right_all`, `bun_knot`, `ponytail_fall`), loại gãy khúc bằng PCHIP + fairing, khử đối xứng máy móc ở mai, gom búi cao trung tâm, mở cánh tóc trái và rủ thẳng mai ôm má/cổ.
- **Dùng chung cho mọi nhân vật HairDeck:**
  - `forge/hairdeck_mesh.py`: thay tiếp tuyến stencil 5 điểm trong `frames()` bằng tiếp tuyến trung bình dây cung mượt; thêm `_clamp_folds()` giữ biên độ khúc cua không tự gập (bảo toàn 100% đường cong êm); chuẩn hóa thể tích dương và tính pháp tuyến đỉnh trọng số diện tích trực tiếp từ tam giác đã định hướng. Thêm ca hồi quy `test_sharp_bend_and_cap_normals_do_not_invert` vào `forge/check-hairdeck.py`.
  - `three/anime-shader.js`: nâng cấp riêng nhánh `cardColor()` (chỉ chạy khi `deckHair == true`, không chạm tóc thường) với phản sáng dị hướng Kajiya-Kay 2 tầng có khử răng cưa `fwidth`, tăng chiều sâu rãnh lớp tóc và viền ngược sáng `rimBack`.

## 6. Kết quả trước/sau, số đo và kiểm thử

### So sánh Vân Tước R2 vs P3a (chỉ sửa lưới) vs R3 (lưới + shader)

| Hạng mục | R2 (`van-tuoc-hair-base`) | P3a (Chỉ sửa lưới) | R3 (`van-tuoc-r3`) |
|---|---:|---:|---:|
| Lọn / Tam giác tóc | `85` / `43,356` | `92` / `46,528` | `92` / `46,528` (`+7.3%`) |
| Dung lượng GLB | `10,728,956 B` | `10,858,100 B` | `10,858,100 B` (`+1.2%`) |
| Draw calls / GPU ms (`face0` / `front`, RTX 3060) | `12` / `0.211 / 0.194 ms` | `12` / `0.215 / 0.195 ms` | `12` / `0.215 / 0.195 ms` |
| Tam giác lệch pháp tuyến (nắp / thành) | `255` (`231` / `24`) | **`0`** (`0` / `0`) | **`0`** (`0` / `0`) |
| Tam giác suy biến / NaN / Non-manifold | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` |
| Cạnh hở (`scalp` có chủ ý) | `212` | `212` | `212` |
| Mắt gần `-35° / 0° / +35°` | `100% / 100% / 88.51%` | `100% / 100% / 100%` | **`100% / 100% / 100%`** |
| Đồng tử `-35° / 0° / +35°` | `100% / 100% / 100%` | `100% / 100% / 100%` | **`100% / 100% / 100%`** |
| IoU toàn tóc (gốc / loại phụ kiện) | `0.6630` / `0.6935` | `0.6735` / `0.7287` | **`0.6735` / `0.7287`** |
| `fringe` IoU | `0.7225` | `0.7535` | **`0.7535`** (`+0.0310`) |
| `crown` IoU (gốc / loại phụ kiện) | `0.7464` / `0.8039` | `0.7831` / `0.8481` | **`0.7831` / `0.8481`** |
| `left` IoU (gốc / loại phụ kiện) | `0.6784` / `0.7001` | `0.6138` / `0.6341` | `0.6138` / `0.6341` |
| `right` IoU (gốc / loại phụ kiện) | `0.4091` / `0.4139` | `0.4166` / `0.5857` | **`0.4166` / `0.5857`** (`+0.1718` sạch) |
| Face NME | `0.02622` | `0.02584` | **`0.02510`** |
| Tiếp xúc thân (`Idle/Walk/Salute`, 144 khung) | `0 / 144` | `0 / 144` | **`0 / 144`** |
| GLTF Validator (`errors / warnings`) | `0 / 0` | `0 / 0` | **`0 / 0`** |

*(Ghi chú vùng `left`: điểm mask giảm nhẹ so với R2 do bỏ hẳn các sợi dài lòa xòa chĩa ra trước ngực `+Z` vốn tạo diện tích phẳng trong hình chiếu 2D nhưng hỏng góc nghiêng `90°` và chạm vai; xem ảnh ghép `compare-before-after.png` và overlay `.build/van-tuoc-hq/van-tuoc-r3-overlay-clean.png`.)*

### Kiểm thử tự động & Đối chứng nhân vật khác

- `py -B forge/check-hairdeck.py`: **8/8 PASS** (kèm ca hồi quy khúc cua gấp + pháp tuyến nắp).
- `py -B forge/check-design.py`: **PASS**.
- `py -B forge/check-portrait.py`: **PASS**.
- `npm --prefix three test`: **19/19 PASS**.
- `node three/check-viewer.mjs van-tuoc-r3`: **VIEWER_OK** (5 viewport, offline capture, download & reload GLB).
- **Đối chứng Liên (`hq-ctrl-lien`):** tái dựng từ `.build/character-1301/characters/deck-lien-a/v1/assets/anime-hairdeck/cards.json` trong `13.52s`, không gọi AI inference, khóa mặt, `10,432` tam giác tóc, **`0` tam giác lệch pháp tuyến**, `0` suy biến.
- **Đối chứng tóc thường (`hq-ctrl-bob`):** chuyển từ `hq-ctrl-lien` sang `hair=anime-bob` trong `6.38s`, xác nhận `proportions` khóa mặt khớp `True`, shader tóc thường giữ nguyên 100%.
- **Đối chứng tái dùng lọn R3 trên nhân vật mới (`hq-ctrl-vt-reuse`):** nạp `characters/van-tuoc-r3/v1/assets/anime-hairdeck/cards.json` cho nhân vật mắt xanh lam mới trong `13.59s`, không gọi AI inference, khóa mặt, hệ số mặc định `(1,1,1,0)`, **`0` tam giác lệch pháp tuyến**.

## 7. Điểm còn lệch / Chưa kiểm tra & Bước tiếp theo

- **Còn lệch nhỏ:** vùng rèm dưới bên trái ở chính diện vẫn hơi thoáng hơn concept một chút (để bảo đảm `0/144` khung chạm vai và giữ góc nghiêng `90°` gọn sạch); chưa gắn trâm lông vàng và dây buộc đỏ (theo đúng phạm vi plan là bỏ phụ kiện).
- **Chưa kiểm tra:** animation chiến đấu tốc độ cao, chạy thử trên thiết bị mobile/WebGL cấu hình thấp, ngân sách tam giác/draw-call của game đích cụ thể, và **quyết định duyệt mỹ thuật cuối cùng của người dùng**.
- **Ảnh so sánh chờ duyệt:**
  - [compare-before-after.png](../../results/van-tuoc-r3/v1/compare-before-after.png) (Concept vs R2 vs R3 ở `0°`, `90°`, `180°`).
  - [compare-angles-lights-motion.png](../../results/van-tuoc-r3/v1/compare-angles-lights-motion.png) (`±35°`, toàn búi, cỡ chơi `158 px`, tách lưới `P3a` vs shader `R3`, ngược sáng `rim`, chuyển động `Idle/Walk/Salute/Turn`).
  - [hair-review.png](../../results/van-tuoc-r3/v1/hair-review.png) và [viewer.html](../../results/van-tuoc-r3/viewer.html).

## 8. Đường dẫn bàn giao và cách hoàn tác

- **Bàn giao:**
  - Công thức & tài sản nguồn: `characters/van-tuoc-r3/v1/` (`recipe.json`, `geometry.json`, `assets/anime-hairdeck/cards.json`, `source.json`), `characters/van-tuoc/sculpt_hair.py`, `characters/van-tuoc/cards-r3.json`.
  - Kết quả dựng, ảnh & viewer offline: `results/van-tuoc-r3/v1/` (`character.glb`, `manifest.json`, `report.json`, `validation.json`, `hair-contact.json`, `hair-review.json`, `hair-review.png`, `compare-before-after.png`, `compare-angles-lights-motion.png`) và `results/van-tuoc-r3/viewer.html`.
  - Nhật ký & công cụ đo: `.build/van-tuoc-hq/`.
- **Cách hoàn tác riêng từng phần:**
  - Về hình khối R2: dùng lại `characters/van-tuoc-r2/v1/assets/anime-hairdeck/cards.json` (nguyên vẹn không bị ghi đè).
  - Hoàn tác riêng shader HairDeck: `git checkout -- three/anime-shader.js` (giữ nguyên lưới R3/P3a).
  - Hoàn tác riêng sửa lưới HairDeck: `git checkout -- forge/hairdeck_mesh.py forge/check-hairdeck.py`.
