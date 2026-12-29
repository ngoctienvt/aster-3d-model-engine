# Phiếu bàn giao cải tiến: Vân Tước R4 & Hệ vật liệu HairDeck tái sử dụng (Three.js)

- **Trạng thái kỹ thuật:** Đã sửa và kiểm tra lại (7/7 phase hoàn tất cổng kỹ thuật)
- **Trạng thái duyệt mỹ thuật:** Chờ người dùng duyệt (`art_approval: pending`)
- **Ngày bàn giao:** 2026-12-29
- **Kế hoạch triển khai:** [plan.md](../261229-0330-hairdeck-r4-threejs/plan.md)
- **Mốc đối chứng bất biến:** `van-tuoc-r3` ([viewer R3](../../results/van-tuoc-r3/viewer.html), `sha256=4a9cd47994be63606d51726f25c0c14a4b78c1da6289bbddcd6b590b023e0d23`)

---

## 1. Mục tiêu và điều kiện xem

- **Mục tiêu tạo hình:** Bám sát [concept Vân Tước](../../characters/van-tuoc/concept.png) (bỏ trâm, dây đỏ, khuyên tai, trang phục, VFX): xử lý khía V cứng ở chân tóc trán, làm mềm phân lớp mái, chỉnh mai bất đối xứng ôm má tự nhiên và tách tầng ngọn đuôi ngựa sau lưng.
- **Mục tiêu chất liệu:** Tóc anime xanh đen mềm (`#171827 -> #292c43 -> #237e89`), rõ chiều sâu giữa các lớp, phản sáng dị hướng theo lọn kiểu Wuthering Waves, không nhựa, không moiré khi xoay 360° hay ở cỡ chơi `158 px`.
- **Mục tiêu tái sử dụng engine:** Chuẩn hóa hợp đồng `hair_material` v1 có preset (`anime-silk`, `anime-silk-lite`, `anime-matte`, `anime-gloss`), tương thích ngược hoàn toàn với GLB R3 cũ, giúp agent sau đổi kiểu/chất liệu qua công thức mà không viết shader hay chạy lại AI.
- **Môi trường đo:** Windows 11, Python 3.13 + NumPy/SciPy/Numba, Node.js + Three.js r187, Chromium WebGL2 trên `NVIDIA GeForce RTX 3060 (ANGLE D3D11 vs_5_0 ps_5_0)`.

---

## 2. Bản giao, mã băm (SHA-256) và tái dựng độc lập

| Tài sản | Đường dẫn | Kích thước / Số lượng | SHA-256 |
|---|---|---|---|
| **Bản giao cuối (`van-tuoc-r4`)** | [character.glb](../../results/van-tuoc-r4/v1/character.glb) | `11,419,664 B` (`+5.17%` so với R3) | `64ab04793f3d7be6e7c433726d76e64ea21e9d1ae369aa03f9bde20a412ef80e` |
| **Tái dựng độc lập (`van-tuoc-r4-repro`)** | [character.glb](../../results/van-tuoc-r4-repro/v1/character.glb) | `11,419,664 B` | `64ab04793f3d7be6e7c433726d76e64ea21e9d1ae369aa03f9bde20a412ef80e` (**Khớp từng byte**) |
| **Viewer offline R4** | [viewer.html](../../results/van-tuoc-r4/viewer.html) | 1 GLB nhúng offline | Xác thực tải về khớp SHA-256 & nạp lại (`VIEWER_OK`) |
| **Công thức R4** | [recipe.json](../../characters/van-tuoc-r4/v1/recipe.json) | 92 cards + `anime-silk` | Nguồn sạch, không phụ thuộc `.build` |
| **Bộ lọn R4** | [cards-r4.json](../../characters/van-tuoc/cards-r4.json) | 92 lọn | `b2214865b96899c710f089a57fb4e5c77a2c619fccc27864eb2d1ab3a6ae45d7` |
| **Cấu hình vật liệu Vân Tước** | [hair-material-r4.json](../../characters/van-tuoc/hair-material-r4.json) | v1 `anime-silk` (`gradient`) | `a1f596ca3bb192dd06a09280178678f4851adaeed963c9681bed9885c5306040` |
| **Texture sợi dùng chung** | [hair-strand.png](../../models/hair-strand.png) | `512×512` linear RGBA (`185,257 B`) | `ac0046da8d95f803bed1daedb53772f21c5cced03d46be4dd90d52bb519716f7` |
| **Mặt nạ sạch (không phụ kiện)** | [hair-portrait-clean.png](../../characters/van-tuoc/hair-portrait-clean.png) | Ảnh đối chứng repo | `7ebba751762047f93656ebf2f9f1a102ef3fd09014dfcd2572098cefaab6b1ed` |
| **Mốc đối chứng R3 (bất biến)** | [character.glb](../../results/van-tuoc-r3/v1/character.glb) | `10,858,100 B` | `4a9cd47994be63606d51726f25c0c14a4b78c1da6289bbddcd6b590b023e0d23` |

### Lệnh tái dựng độc lập (không phụ thuộc `.build`)

```powershell
py -B characters/van-tuoc/build-model.py --name van-tuoc-r4 --hairdeck characters/van-tuoc/cards-r4.json --hair-material characters/van-tuoc/hair-material-r4.json
py -B characters/van-tuoc/build-model.py --name van-tuoc-r4-repro --hairdeck characters/van-tuoc-r4/v1/assets/anime-hairdeck/cards.json --hair-material characters/van-tuoc/hair-material-r4.json
```

---

## 3. Phân tách thay đổi: Tự động dùng chung vs Chỉnh riêng nhân vật

### Thay đổi dùng chung trong Engine (mọi nhân vật HairDeck hưởng lợi)
1. **Chân tóc trán tự nhiên (`forge/hairdeck_mesh.py`):** Thay khía V sâu `-0.28*exp(-(part/0.06)^2)` và răng cưa `0.08*sin(32*a)` trong `scalp()` bằng đường vòm trán mượt.
2. **Dữ liệu lọn bake xác định (`forge/hairdeck_mesh.py`, `forge/glb.py`):** Bổ sung `TEXCOORD_2` (KD-tree inter-layer AO + dấu scalp/tip với scalp = `-1.0`) và `TEXCOORD_3` (pha từng lọn + độ mỏng truyền sáng).
3. **Hợp đồng vật liệu v1 (`forge/hairdeck_material.py`, `forge/anime_input.py`, `forge/anime_options.py`, `forge/hairdeck_author.py`, `forge/anime-design.py`, `forge/three_session.py`, `forge/three_glb.py`):** 4 preset tái sử dụng (`anime-silk`, `anime-silk-lite`, `anime-matte`, `anime-gloss`), mặc định `colorMode="source"`, kiểm tra miền/hex/xung đột màu, lộ diện trong `--catalog`, kèm sinh texture sợi tuyến tính `models/hair-strand.png` không moiré (tần số hài `<= 53`).
4. **Runtime & Shader Three.js (`three/container.js`, `three/character.js`, `three/anime-shader.js`):** Xác thực `hairMaterial` & `hair_strand` (`512×512`), nạp `NoColorSpace` linear mipmap, giữ nhánh `cardColorLegacy()` cho GLB cũ (`hairMatVersion=0`), cô lập uniform giữa nhiều nhân vật, và triển khai 6 thành phần trong `cardColorV1()`.
5. **Bộ đo & kiểm thử tái sử dụng (`forge/hairdeck_eval.py`, `forge/check-hair-r4-motion.py`, `three/inspect-hair-r4.mjs`, `three/tests/hair-material.test.mjs`, `forge/check-hairdeck.py`):** Không chứa số đo hay nhãn cứng.

### Chỉnh riêng cho Vân Tước (trong bản sao công thức/script nhân vật)
1. **`characters/van-tuoc/sculpt_hair.py --stage r4`:** Đọc bất biến `cards-r3.json` (xác minh SHA-256, từ chối ghi đè, giữ nguyên `--stage p2c`) để xuất `characters/van-tuoc/cards-r4.json`: làm mềm phân lớp mái, chỉnh đường cong S bất đối xứng ở hai lọn mai ôm má, và phân tầng nhẹ ở ngọn đuôi ngựa.
2. **`characters/van-tuoc/hair-material-r4.json`:** Cấu hình bảng màu riêng Vân Tước (`anime-silk`, `colorMode="gradient"`, `#171827 -> #292c43 -> #237e89`, `tipStart=0.68`).

---

## 4. Bằng chứng kỹ thuật & Kiểm thử (Phiên chạy `van-tuoc-r4`)

### 4.1. Bộ kiểm thử tự động & Cổng xác thực
| Lệnh kiểm thử | Kết quả | Log lưu tại |
|---|---|---|
| `py -B forge/check-hairdeck.py` | **9/9 PASS** | `.build/van-tuoc-r4/p7-check-hairdeck.log` |
| `py -B forge/check-design.py` | **8/8 PASS** | `.build/van-tuoc-r4/p7-check-design.log` |
| `py -B forge/check-portrait.py` | **5/5 PASS** | `.build/van-tuoc-r4/p7-check-portrait.log` |
| `npm --prefix three test` | **21/21 PASS** (gồm legacy R3 `hairMatVersion=0` & cô lập uniform) | `.build/van-tuoc-r4/p7-npm-test.log` |
| `node three/review.mjs van-tuoc-r4 v1` | **`THREE_REVIEW_OK`** (`0` glTF errors, `0` warnings, `0` issues) | `.build/van-tuoc-r4/p7-review.log` |
| `py -B forge/hairdeck_eval.py van-tuoc-r4` | Khóa nhận diện `body/anime/rig/animations = true`; mắt `100%/100%/100%`; `0` lỗi lưới | `.build/van-tuoc-r4/p7-eval.log` |
| `py -B forge/check-hair-contact.py van-tuoc-r4` | **`0/144`** mẫu xuyên thân (`Idle/Salute/Walk`, sai số 0,1 mm) | `.build/van-tuoc-r4/p7-contact.log` |
| `py -B forge/check-hair-r4-motion.py van-tuoc-r4` | **`0.0 mm`** chồng lấn bề mặt (`cheek_jaw`, `neck_shoulder`, `back_tail`) trên cả 3 clip | `.build/van-tuoc-r4/p7-motion.log` |
| `node three/preview.mjs van-tuoc-r4 v1` | **`THREE_PREVIEW_OK 1 GLB`** | `.build/van-tuoc-r4/p7-preview.log` |
| `node three/check-viewer.mjs van-tuoc-r4` | **`VIEWER_OK`** (5 viewports, offline, download khớp SHA-256, reload) | `.build/van-tuoc-r4/p7-viewer.log` |
| `node three/inspect-hair-r4.mjs ablation ...` | **`ABLATION_OK`** (`28` ảnh, `leakOk: true`: `14 -> 28 -> 28 -> 14` textures) | `.build/van-tuoc-r4/p7-ablation.log` |

### 4.2. Khóa nhận diện, Lưới, Mắt và Chuyển động
- **Khóa nhận diện (so dữ liệu giải mã với R3):** `body = true`, `anime = true` (đủ 9 morph targets), `rig = true` (80 xương), `animations = true` (3 clip `Idle/Salute/Walk`), `foot_mm = 1.4600 mm`.
- **Kiểm tra lưới tóc (`23,555` đỉnh, `46,528` tam giác = `+0.0%` so với R3):** `0` chỉ mục lỗi, `0` NaN, `0` pháp tuyến hỏng, `0` tổng trọng số lỗi, `0` tam giác suy biến, `0` tam giác đảo chiều (`min_dot = 0.1318`), `0` cạnh không đa tạp, `0` hướng lọn gãy (`broken_strand_dir = 0`), `212` cạnh hở nằm đúng mép nắp scalp như R3.
- **Độ thoáng mắt & IoU vùng tóc (so với R3 trên mặt nạ sạch không phụ kiện):**
  - Đồng tử gần tại `-35° / 0° / +35°`: **`100.0% / 100.0% / 100.0%`**, `0` cảnh báo mắt.
  - Mặt nạ sạch: `crown = 0.8294`, `fringe = 0.7303`, `left = 0.6105`, `right = 0.5898` (R3: `right = 0.5857`), tổng sạch `0.7113` (thô có phụ kiện: `0.6565`).
- **Kiểm tra bổ sung khoảng cách bề mặt (3 clip thật) & thử ứng suất tổng hợp:**
  - `Idle / Salute / Walk`: `cheek_jaw` tối thiểu `1.24 mm` (`0.0 mm` overlap), `neck_shoulder` `7.78–8.00 mm` (`0.0 mm` overlap), `back_tail` `48.59–66.31 mm` (`0.0 mm` overlap).
  - **Thử ứng suất tổng hợp quay đầu đột ngột ±45°:** `neck_shoulder` vẫn `0.0 mm` overlap (`7.54–7.64 mm`); phần đuôi sau (`Mane`/`Ends`, không có vật lý va chạm runtime) có chạm nhẹ lưng/vai tối đa `7.19 mm` ở `turn_left_45` và `0.81 mm` ở `turn_right_45`. Đây là giới hạn thực tế đã ghi nhận công khai.

### 4.3. Sáu thành phần chất liệu (Ablation trên `van-tuoc-r4`, cùng camera & exposure)
Xem ảnh kiểm chứng tại [compare-ablation.png](../../results/van-tuoc-r4/v1/compare-ablation.png) và [compare-lighting-spin.png](../../results/van-tuoc-r4/v1/compare-lighting-spin.png):

| # | Thành phần | Hiện thực | Tác động quan sát khi bật/tắt | Quyết định |
|---|---|---|---|---|
| 1 | Hướng lọn (`strandDir`) | UV phụ + skinning `strandDir`, chặn vector gần 0 | Ảnh màu giả mượt liên tục, `0` lọn gãy, vệt sáng trượt đúng hướng khi xoay 360° | **Giữ** |
| 2 | Chuyển màu (`gradient`) | Nội suy dọc cung chuẩn hóa, `TEXCOORD_2.y` khóa scalp (`-1.0`) & bảo vệ mái | Tách rõ chân xanh đen (`#171827`) -> thân (`#292c43`) -> ngọn ngọc (`#237e89`), không đổi màu sai ở mái | **Giữ** |
| 3 | Chi tiết sợi (`strandDetail`) | `models/hair-strand.png` linear mipmap + micro-normal `dH/dU` + lọc `fwidth` theo khoảng cách | Cận cảnh 1:1 mềm tơi thành sợi mịn thay vì ống trơn; xoay 360° & 158 px không moiré | **Giữ** (`0.68`) |
| 4 | Bóng giữa lớp (`occlusion`) | Bake KD-tree xác định (`TEXCOORD_2.x`), nhuộm sắc bóng có độ bão hòa | Đọc rõ lớp tóc trong/dưới tối hơn lớp ngoài ở mái, mai và búi | **Giữ** (`0.62`) |
| 5 | Phản sáng cách điệu (`specular`) | Hai dải Marschner/Kajiya–Kay R + TRT lệch pha sợi (`strandMap.b`) | Dải sáng liền khối theo mái và đuôi, mềm kiểu lụa, không lóe nhựa trắng | **Giữ** (`0.64 / 0.30`) |
| 6 | Viền & truyền sáng (`rim + transmission`) | Tách rim khỏi ánh xuyên ngọn mỏng (`TEXCOORD_3.y`), sửa `1.0 - smoothstep(-0.55, 0.15, nl)` | Đèn sau tách rõ đường bao và ngọn mỏng, không viền neon, không xuyên da đầu | **Giữ** (`0.36 / 0.16`) |

### 4.4. So sánh hiệu năng công bằng (WebGL2, RTX 3060, `768×768` & `158×158`, DPR=1, 60 warmup, 3 lượt xen kẽ × 180 khung = 540 mẫu/góc, `0` mẫu disjoint)
Dữ liệu đầy đủ tại `.build/van-tuoc-r4/phase4-6/benchmark.json` (lưu ý `van-tuoc-r4` có GLB trùng SHA-256 hoàn toàn với `D_r4_mesh_r4_mat`):

| Biến thể | Draw calls | Tam giác vẽ | Kích thước GLB | Load med (ms) | `face0` GPU med / p95 (ms) | `front` GPU med / p95 (ms) | `game158` GPU med / p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A** (`van-tuoc-r4-base`, R3) | 12 | 276,620 | 10.86 MB | 686.6 | 0.2386 / 0.8428 | 0.2181 / 0.5755 | 0.1434 / 0.1586 |
| **B** (`van-tuoc-r4-b2`, chỉ hình) | 12 | 276,620 | 10.86 MB | 506.1 | 0.2376 / 0.2447 | 0.2181 / 0.2314 | 0.1434 / 0.1526 |
| **C** (`van-tuoc-r4-c`, chỉ vật liệu) | 12 | 276,620 | 11.42 MB | 539.4 | 0.2652 / 0.3881 | 0.2212 / 0.2302 | 0.1475 / 0.1567 |
| **D** (`van-tuoc-r4`, bản giao) | **12** | **276,620** | **11.42 MB** (`+5.2%`) | **590.8** | **0.2662 / 0.2755** (`+11.6%` med) | **0.2221 / 0.2304** (`+1.8%` med) | **0.1485 / 0.1577** (`+3.6%` med) |
| **D_lite** (`anime-silk-lite`) | 12 | 276,620 | 11.42 MB | 535.0 | 0.2662 / 0.2775 | 0.2222 / 0.2345 | 0.1475 / 0.1577 |

- **Kết luận tối ưu:** Cả `draw calls` (12), tam giác tóc (`+0.0%`), dung lượng GLB (`+5.17% <= +10%`) và chi phí GPU (`+1.8%` đến `+11.6% <= +15%`) đều nằm trong ngưỡng mục tiêu trên GPU phát triển. Vì `D_lite` cùng lưới và không cần cắt hình học gây gãy silhouette, **giữ một lưới sạch duy nhất** và vẫn cung cấp sẵn preset `anime-silk-lite` cho dự án cần tiết kiệm nhẹ ALU.

### 4.5. Đối chứng đa nhân vật & Đo hiệu quả tái sử dụng cho Agent sau
- **Liên (`r4-ctrl-lien-new`, HairDeck độc lập + `anime-silk`):** Dựng xong trong **`14.68 s`** (1 lệnh, 0 vòng AI, 1 ảnh review), khóa mặt `True`, `0` lỗi lưới, giữ màu nguyên bản Liên, **không rò màu xanh ngọc hay chỉ số lọn Vân Tước**.
- **Nhân vật màu sáng (`r4-ctrl-silver`, `anime-gloss` + gradient bạc `#646c80 -> #c6cddc -> #eef3ff`):** Dựng xong trong **`22.04 s`** (1 lệnh, 0 vòng AI), hiển thị dải sáng và phân lớp rõ trên tông sáng.
- **Mẫu ngoài HairDeck (`r4-ctrl-bob-new`, `anime-bob`):** Dựng xong trong **`6.66 s`**, khóa mặt `True`, hình ảnh không bị ảnh hưởng bởi nhánh HairDeck.
- **Tương thích ngược GLB R3 cũ:** Test tự động `three/tests/hair-material.test.mjs` xác nhận `results/van-tuoc-r3/v1/character.glb` nạp sạch với `hairMatVersion=0` và cô lập uniform khi đặt cùng cảnh với `van-tuoc-r4`.

---

## 5. Điểm còn yếu, giới hạn & Phần chưa kiểm tra

1. **Dải scalp mỏng sát chân đường ngôi (nhẹ):** Ở góc crop cận 1:1 trán (và dễ thấy hơn một chút trên mẫu tóc bạc `r4-ctrl-silver`), vẫn còn thấy một dải hẹp của lớp scalp trơn ngay dưới vòm đường ngôi. Đã cải thiện rất rõ so với khía V đen của R3 nhưng vẫn có thể phủ thêm độ nhám sợi cho scalp ở vòng sau nếu người dùng yêu cầu.
2. **Đuôi tóc trong ứng suất quay nhanh tổng hợp:** Dưới phép thử quay đầu đột ngột `±45°`, bó đuôi sau (`Mane`/`Ends`, không có spring va chạm runtime) có vùng chạm bề mặt lưng tối đa `7.19 mm` ở `turn_left_45`. Các clip thật (`Idle/Salute/Walk`) đều `0.0 mm`.
3. **Chưa kiểm tra:** Mobile/WebGL low-end GPU, clip chạy tốc độ cao/chiến đấu, trang phục/phụ kiện nhiều lớp, ngân sách nhiều nhân vật đồng thời trên máy đích của game.
4. **Runtime hiển thị:** Chuẩn đẹp nhất đạt trên runtime Three.js của Aster (`three/character.js` + `three/anime-shader.js`). Các trình xem glTF thông thường không hỗ trợ shader Aster sẽ chỉ hiển thị màu đỉnh dự phòng.

---

## 6. Bộ ảnh & Viewer bàn giao để người dùng duyệt mỹ thuật

- **Viewer 3D offline (xoay, đổi đèn, xem chuyển động `Idle/Walk/Salute`, tải GLB):** [results/van-tuoc-r4/viewer.html](../../results/van-tuoc-r4/viewer.html)
- **So sánh Concept / R3 / R4 (0°, ±35°, 90°, 180°, crop 1:1 trán/mai/đuôi, 158 px, chuyển động):** [compare-concept-r3-r4.png](../../results/van-tuoc-r4/v1/compare-concept-r3-r4.png)
- **Phân tách hiệu ứng A / B / C / D (Hình khối vs Chất liệu):** [compare-abcd.png](../../results/van-tuoc-r4/v1/compare-abcd.png)
- **Bảng bật/tắt 6 thành phần chất liệu:** [compare-ablation.png](../../results/van-tuoc-r4/v1/compare-ablation.png)
- **Bảng ánh sáng (nền sáng/tối) & Xoay liên tục 360° (12 góc):** [compare-lighting-spin.png](../../results/van-tuoc-r4/v1/compare-lighting-spin.png)
- **Gói tóm tắt cho agent kế tiếp:** [hair-review.png](../../results/van-tuoc-r4/v1/hair-review.png) & [hair-review.json](../../results/van-tuoc-r4/v1/hair-review.json)
- **Hoàn tác an toàn (không dùng `git checkout`):** Mở lại [viewer R3](../../results/van-tuoc-r3/viewer.html) hoặc dựng lại từ `characters/van-tuoc/cards-r3.json` (không truyền `--hair-material`).

### Phiếu duyệt mỹ thuật (dành cho người dùng chốt)
- [ ] Đường ngôi & chân tóc trán (hết khía V, độ tự nhiên của lớp scalp)
- [ ] Phân lớp mái & độ thoáng mắt
- [ ] Đường cong mai bất đối xứng hai bên má
- [ ] Búi tóc cao, đuôi ngựa sau lưng & chuyển màu xanh đen -> xanh ngọc
- [ ] Cảm giác chất liệu (độ mềm sợi, bóng giữa lớp, dải sáng lụa, ngược đèn)
- [ ] Chuyển động trong viewer (`Idle`, `Salute`, `Walk`)
