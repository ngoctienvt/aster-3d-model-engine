# Art Bible · Thánh Đường Băng Vọng (Ice Cathedral)

> **Chuẩn đồ họa khóa cứng:** **Stylized Anime Semi-PBR** — Ánh sáng, tỷ lệ kiến trúc & khí quyển kiểu **Wuthering Waves (*Mt. Firmament / Rinascita*)** × Độ sạch chất liệu, hình khối sắc & tương phản chiến đấu kiểu **Granblue Fantasy: Relink / DragonSword**.
>
> **Phạm vi áp dụng:** Toàn bộ asset môi trường (`D:\3D Model Engine` — Marmor 0.8.0 & Blender 5.2 Cycles) và shader/ánh sáng runtime (`E:\Coop-rpg-threejs\src\client\levels\ice-cathedral\`).

---

## 1. Triết lý thẩm mỹ (Visual Pillars)

1. **Hòa tuyệt đối với dàn nhân vật hiện tại (`Iuno`, `Augusta`, `Shorekeeper`, `frost-brute.glb`):**
   - Nhân vật & quái dùng **cel-shading 2 nấc sắc nét + viền tối (`uOutline`) + SDF face shadow kiểu WuWa**.
   - **Môi trường KHÔNG có viền đen outline** để nhân vật và quái tự tách nổi ngay lập tức khỏi nền.
   - Môi trường dùng **Semi-PBR stylized**: bóng đổ mềm 2 nấc ám xanh chàm, mặt đá/tuyết sạch kiểu vẽ tay (không nhiễu ảnh chụp rối mắt), nhưng **băng tinh thể và đồng cổ có độ bóng PBR thật (GGX specular sắc + metallic reflection)**.
2. **Đọc chiến đấu trong `< 1 giây` (Combat-First Value Hierarchy):**
   - Nền sàn & tường đi bộ **sâu và trầm hơn chuẩn Genshin ~20–25%** để mọi cú chém bạc lam của Iuno, vết nứt tím phát sáng trên quái, lóe **vàng** (đánh chặn) và **đỏ** (né) bật lên điện ảnh ngay cả giữa giao tranh hỗn loạn.
   - **Luật vàng Black-and-White Check:** Khi chuyển ảnh chụp màn hình sang grayscale:
     - Sàn & tường đi bộ nằm trong dải độ sáng **18% – 48%** (riêng mảng tuyết rìa không vượt quá **72%** để không tranh với hiệu ứng).
     - Nhân vật, quái và điểm tương tác (lò lửa, rương, bàn thờ) có tương phản nội bộ mạnh (**15% – 85%**).
     - Lõi chiêu thức & lóe parry/dodge chiếm đỉnh sáng **90% – 100%** (duy nhất nhóm này vượt ngưỡng bloom mạnh).
3. **Tương phản Nóng–Lạnh kịch tính (Dramatic Warm vs. Cold):**
   - Tổng thể thế giới chìm trong sắc **lam chàm sông băng – tím lạnh chiều sâu** của *Mt. Firmament*.
   - **Lò lửa (`BRAZIERS`)** là neo thị giác ấm duy nhất (cam hổ phách trầm `#e87a24` → lõi `#ffdfa0`, nghiêng về đỏ cam thay vì vàng chanh để không nhầm với lóe vàng đánh chặn).
4. **Kiến trúc đại cảnh kiểu Rinascita × Mt. Firmament:**
   - Thánh đường Gothic cổ đại bị sông băng nuốt chửng: **tỷ lệ đứng vươn cao, hùng vĩ** (vòm hành lang >= 4.8 m, cửa hoa hồng vỡ 14 m, ống đàn phong cầm đóng băng), nhưng vẫn chừa khoảng thoáng tuyệt đối ở cạnh nam (`+Z`) cho `ChaseCamera`.

---

## 2. Bảng màu & Thông số Vật liệu Semi-PBR (Material Spec)

### 2.1. Màu cấm dùng cho Môi trường (dành riêng cho Gameplay)
| Đối tượng Gameplay | Màu giữ riêng | Quy tắc với Môi trường |
|---|---|---|
| Iuno & chiêu Nguyệt | Lam bão hòa `#2e7dff` + trắng bạc `#f2f7ff` | Sàn/tường tuyệt đối tránh lam bão hòa cao |
| Quái băng (`frost-brute`, v.v.) | Đá xám đen `#242a3a` + vết nứt tím `#b688ff` | Không dùng phát sáng tím bão hòa trên tường/cột thường (chỉ dùng rất nhẹ ở lõi `Nốt Đọng` Boss 1) |
| Tín hiệu Đánh chặn / Né | Vàng chanh sáng `#ffe44d` / Đỏ rực `#ff2e3b` | Vàng đồng kiến trúc luôn giữ tông **đồng cổ trầm ấm**, lò lửa nghiêng về **đỏ cam** |

### 2.2. Bảng vật liệu Môi trường (dùng chung cho Marmor, Blender `stylized_pbr_library` & Three.js)

| Mã vật liệu | Ứng dụng | Albedo (sRGB) | Crevice / Shadow Tint | Roughness | Metallic | Đặc tính Semi-PBR |
|---|---|---|---|---|---|---|
| `ice_granite` | Sàn đá phiến, tường Gothic, trụ | `#2e3b52` → `#495b78` | `#121b30` (chàm tím sâu) | `0.68 – 0.88` | `0.0` | Cạnh vát sáng nhẹ (edge wear), mặt bị gió mài giảm roughness xuống `0.58` bắt specular nhẹ |
| `ice_granite_dark` | Chân tường, bậc thềm, viền phào | `#1d2638` → `#303e57` | `#0d1324` | `0.72 – 0.90` | `0.0` | Neo trọng lượng dưới sàn, làm nổi bật gạch sàn & nhân vật |
| `ice_snow` | Tuyết phủ trên gờ đá, đụn tuyết rìa | `#aebfd6` → `#cedcec` | `#4d6894` (xanh băng lạnh) | `0.80 – 0.94` | `0.0` | **Trần sáng tối đa `#D4E2F0`** (tránh cháy bloom); lấp lánh micro-sparkle rất mảnh khi xoay camera |
| `ice_glacier` | Vách sông băng, lõi băng dày | `#1c4c73` → `#4896c2` | `#0c2442` | `0.18 – 0.36` | `0.0` | Mặt cắt sắc, Fresnel rim xanh ngọc `#7de2ff`, subsurface mờ ở cạnh mỏng |
| `ice_crystal` | Cột băng chiến đấu, sàn băng trơn, gai cổng | `#256899` → `#76c9eb` | `#103259` | `0.08 – 0.22` | `0.0` | **Parallax 2 lớp vết nứt bên trong** + GGX hard specular glint vẽ tay |
| `ice_brass` | Phù điêu Thánh đường, viền lò lửa, ống đàn | `#9c763b` → `#c9a259` | `#3b2a17` | `0.26 – 0.45` | `0.85` | Phản chiếu kim loại sắc nét kiểu *Rinascita / Granblue Relink*, có lớp sương mờ ở kẽ hở |
| `ice_iron_frost` | Thân lò lửa, khung cổng portcullis, móc xích | `#242b38` → `#3c4657` | `#10151f` | `0.38 – 0.58` | `0.75` | Kim loại rèn tối phủ sương giá ở mặt hướng lên (`normal.z > 0.6`) |
| `ice_pine_bark` | Cây thông đông cứng ngoài rìa vực | `#231f28` → `#3d3742` | `#110e16` | `0.82 – 0.95` | `0.0` | Thân tối gân guốc tạo silhouette tương phản mạnh trên nền tuyết/trời |

---

## 3. Ánh sáng, Bầu trời & Khí quyển (Mt. Firmament Lighting Model)

- **Hướng nắng chính (`uSun`):** Giữ vector nhất quán từ `src/small-magic/air.js`, góc xiên thấp để tạo bóng đổ dài rõ hình khối cột/vòm và **rim light ngược nắng** sắc nét dọc vai Iuno & cạnh băng.
- **Màu nguồn sáng khi vào Map Băng (`goAway(true)`):**
  - `uSunCol`: `#e8f1ff` (trắng lạnh sắc nét, hơi ấm rất nhẹ ở vùng sáng).
  - `uSkyCol`: `#4c6ec7` (ánh sáng bầu trời xanh chàm sâu — giữ vùng tối có sắc xanh tím sạch, không bệt đen).
  - `uHaze` (sương tầm trung/xa): `#6e93cc` chuyển dần về `#243963` ở đường chân trời xa (phân tách rõ 3 lớp: cận cảnh chiến đấu trong trẻo → trung cảnh xanh mờ → núi tuyết viễn cảnh chìm sương).
- **Bóng đổ thật (`world.js` `lamp` 4096×4096 tái sử dụng):**
  - Frustum bám `feet` ở `HALL_UP = 90`, rộng `44 m × 44 m`, snap tọa độ theo `texelSize = 44 / 4096` để triệt tiêu rung bóng.
- **Đèn lò lửa (`uFires[8]`):** Màu cam hổ phách `#f27c22`, bán kính gọn `<= 5.5 m`, nhấp nháy nhẹ `±6%`, hắt ánh cam ấm lên cạnh băng và kim loại `ice_brass` lân cận.
- **Bầu trời & Điểm nhấn khí quyển:**
  - Sky dome: thiên đỉnh `#0a1329` → giữa trời `#1d3566` → chân trời `#6a94cc`.
  - Dải cực quang mờ xanh ngọc – lam nhạt trôi chậm trên đỉnh `BOSS_HALL`.
  - Volumetric god-rays xiên qua `broken_rose_window_backdrop` (4–6 chùm sáng mềm, additive depth-fade).
  - Tuyết rơi 3 lớp + sương lạnh là là dưới chân vực (`y < -0.5 m`).

---

## 4. Quy chuẩn Hình học, Tỷ lệ & Camera (Technical Contract)

| Hạng mục | Quy chuẩn khóa cứng | Lý do |
|---|---|---|
| Đơn vị & Hệ trục | Mét (`1 unit = 1 m`), nguồn Z-up (Marmor/Blender) → xuất glTF **Y-up**, mặt trước `-Y` → `+Z` | Khớp 100% Three.js & `walkable-shape.ts` |
| Lưới kiến trúc | **4.0 m × 4.0 m** (bội số nguyên của `tile_sheet` `size = 4 m`) | Không đứt mạch gạch/đá tại mối ghép |
| Chiều cao tham chiếu | Iuno `1.72 m`, Giáp Sương `2.8 m`, Ca Trưởng `3.5 m` | Tường hành lang `4.6 m`, vòm thông thủy `>= 4.8 m`, cửa hoa hồng Boss `14.0 m` |
| Quy tắc Camera (`ChaseCamera`, `BACK = 6.4 m`) | Cạnh nam (`nz >= 0.35`): chỉ dùng `low_parapet_south` (`0.85–1.25 m`) + đụn tuyết thấp. Mọi vòm/trụ cao gắn cờ `occludable` chạy **Bayer 4×4 dither fade** khi chắn tia camera → player | Tuyệt đối không che khuất người chơi trong lối hẹp `r = 2.6–2.8 m` |
| Pivot | Cố định tại gốc `(0, 0, 0)` mặt đáy `z = 0` (không dùng `pivot()` trong Marmor cho mảnh tĩnh) | Đặt trực tiếp lên `HALL_UP` không lệch độ cao, `game_ready` sinh collision đúng |
| Texel Density | Sàn & tường gần (`< 6 m`): **512 px/m** (`2048px / 4 m`); vách trung (`6–18 m`): **256 px/m**; núi xa: **64–128 px/m** | Sắc nét ở khoảng cách camera cận chiến, không bể hạt |
| Ngân sách WebGL (1080p, DPR 1.25) | **`>= 60 FPS`**, **`<= 120` draw calls**, **`<= 180.000` tris hiển thị**, gói Chương 1 **`<= 25 MB`** | Mượt trên máy tầm trung & co-op đông hiệu ứng |

---

## 5. Phân công Công cụ trong `D:\3D Model Engine`

- **Bước 0 — Concept 2D (GPT `gpt-image-2` tại `art/ice-cathedral/`):**
  - 2 ảnh Mood toàn cảnh (`concept/mood-corridor.png`, `concept/mood-boss-hall.png`).
  - 6 Design Sheet trực giao trên nền trắng (`sheets/<name>/`) cho 6 Hero Props: `archway_grand_8m`, `brazier_great`, `broken_rose_window_backdrop`, `cathedral_statue_fallen`, `artifact_altar`, `chest_ice_reliquary`.
- **Marmor 0.8.0 (`recipes/ice-cathedral/*.marmor`):**
  - 4 texture sheet dùng chung (`t_cathedral_flagstone`, `t_bare_ice_glacier`, `t_packed_snow`, `t_gothic_trim`) + 16 mảnh kiến trúc mô-đun & đạo cụ cứng (`_LOD0`, `_LOD1`, kiểm `marmor lint` 0 `Z_FIGHT` / 0 `GRAZING_GAP`, `gltf-validator` 0 error/warning).
- **Blender 5.2 Cycles (`props/forge.py` với `STYLIZED_PBR_MODE = True` + `stylized_pbr_library()`):**
  - 15 asset hữu cơ (vách sông băng, đá tuyết, cụm tinh thể, cột chiến đấu kèm 4 mảnh vỡ 3D, cổng gai băng 3D, tượng đổ nát, cây thông đông cứng, núi hậu cảnh) xuất đủ **Albedo + Normal + ORM**, kiểm `props/check.py` `>= 92%` silhouette overlap (kèm `--sheet` cho Hero Props).

---

## 6. Cổng duyệt Mỹ thuật (AAA Visual Sign-Off Checklist)

Một phân khu chỉ được coi là đạt chuẩn **Stylized Anime Semi-PBR** khi vượt qua đủ 6 câu hỏi kiểm chứng:
1. **Hòa nhân vật:** Iuno và `frost-brute.glb` đứng trên sàn có cùng hướng nắng, cùng tông bóng chàm, không bị cảm giác "dán đè"?
2. **Đọc combat `< 1s`:** Chuyển ảnh sang đen trắng vẫn tách rành mạch Iuno, quái, vòng phép mặt đất và tín hiệu vàng/đỏ?
3. **Phân biệt vật liệu:** Nhìn thoáng 1 giây nhận ra ngay 4 chất liệu khác nhau: đá mờ, tuyết mềm, băng trong có chiều sâu parallax, và đồng cổ bắt sáng kim loại?
4. **Chiều sâu 3 lớp:** Luôn thấy đủ 3 lớp không gian (cận cảnh chiến đấu sắc → trung cảnh vòm/vách băng → viễn cảnh núi tuyết/cực quang chìm sương)?
5. **Camera sạch 100%:** Đi hết lối hẹp `r = 2.6 m` và xoay camera 360° quanh `BOSS_HALL` không có điểm mù nào che Iuno?
6. **Hiệu năng thật:** `>= 60 FPS`, `<= 120` draw calls, `<= 180k` tris khi chiến đấu đông quái & nhiều chiêu phép.
