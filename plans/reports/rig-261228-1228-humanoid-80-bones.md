# Nấc 1 · Bộ xương chuẩn Humanoid 80 xương, bàn tay 5 ngón khớp rời và cầu retargeting Godot

Trạng thái: **đã hoàn thiện và kiểm tra lại** trên Godot `4.8-stable` Forward+ (NVIDIA GeForce RTX 3060).

- **Mục tiêu:** Mở rộng rig dùng chung của Aster Atelier từ `44` lên **`80` xương** tương thích chuẩn **`SkeletonProfileHumanoid`** của Godot 4 (bổ sung 30 xương ngón tay 3 đốt, 2 xương mũi chân `ToeL/R` và 4 xương chống xoắn cánh tay `UpperArmTwist`/`ForearmTwist`), nâng cấp `body` giải phẫu có bàn tay 5 ngón khớp rời, xương đòn 3D và giữ **tương thích 100%** với toàn bộ 196 mảnh đồ và hệ kiểm thử hiện có.
- **Thay đổi dùng chung tại nguồn:**
  1. [forge/rig.py](../../forge/rig.py): Giữ nguyên 44 chỉ số xương gốc `0..43`, nối thêm 36 xương ở `44..79`:
     - `ToeL/R` (con của `FootL/R`),
     - `UpperArmTwistL/R` (con lá của `ArmL/R`), `ForearmTwistL/R` (con lá của `ElbowL/R` — không phá chuỗi IK `Arm -> Elbow -> Wrist`),
     - 30 xương ngón tay `{Thumb,Index,Middle,Ring,Little}{1,2,3}{L,R}` (con của `WristL/R`),
     - Bổ sung hàm trọng số `arm_twist_weights`, `foot_toe_weights`, `finger_weights` và bảng `HUMANOID_MAP` (52 xương chuẩn Godot Humanoid).
  2. [forge/anatomy.py](../../forge/anatomy.py): Gắn 5 ngón tay theo trọng số 3 đốt khớp thực, điêu khắc gò ngón cái (`thenar`), thêm gờ xương đòn 3D (`_neck_shape`), gắn trọng số chống xoắn tay `arm_twist_weights` và trọng số mũi chân `foot_toe_weights` trên `body`.
  3. [godot/character/humanoid.gd](../../godot/character/humanoid.gd) & [godot/character/wardrobe.gd](../../godot/character/wardrobe.gd):
     - Cung cấp `actor.humanoid_bone_map()` trả về `BoneMap` gắn sẵn `SkeletonProfileHumanoid` (52/52 xương chuẩn đều khớp cấu trúc phân cấp của Godot).
     - `solve_twist`: tự động tách thành phần xoắn trục (swing–twist) chia 52% xoắn cổ tay lên `ForearmTwist` và 34% bù xoắn vai lên `UpperArmTwist`.
     - `solve_fingers`: tự động tạo dáng bàn tay anime theo ngữ cảnh (`Idle`/`Walk` thả lỏng bậc thang, `Cast`/`Charge` xòe cong pháp thuật, `Guard`/`Punch` nắm đấm, `Run` nắm nhẹ, `Salute` duỗi phẳng) khi clip không có track ngón tay riêng, và tự động nhường về `IDENTITY` cho morph `GripL`/`GripR` khi tay cầm vũ khí/khiên/đồ vật.
     - `solve_toes`: gập mũi chân lên tự nhiên trong pha nhấc gót (`Walk`/`Run`/`Jog`) mà không làm mũi chân chìm dưới sàn.
  4. [forge/retarget.py](../../forge/retarget.py) & [godot/tools/action-baker.gd](../../godot/tools/action-baker.gd): Mở rộng hỗ trợ nhập tùy chọn track `ToeL/R` và 30 xương ngón tay từ GLB Mixamo / UAL / Godot Humanoid, vẫn tương thích ngược hoàn toàn với `actions.json.gz` 20 xương hiện có.
  5. [godot/tests/humanoid-test.gd](../../godot/tests/humanoid-test.gd): Bài kiểm thử tự động xác minh 80 xương, `BoneMap` 52 xương `SkeletonProfileHumanoid`, toán học twist, dáng ngón tay theo clip, nhường `Grip` khi cầm vũ khí và giới hạn gập mũi chân.
- **Bằng chứng đo đạc, đối chứng & kiểm thử:**
  - Dựng lại trọn bộ **196 GLB** (`python forge/build.py`) + bake Godot (`BAKE_OK 196 independent pieces / 80 bones`) + `forge/verify.py` (`196 independent items, 634 blend shapes`, tiếp đất `Idle -0.12 mm`, `Walk -1.17..1.33 mm`).
  - Toàn bộ **8/8 bộ kiểm thử đạt 0 lỗi**:
    - `humanoid-test`: `bones=80 mapped=52 checked=175 failed=0`
    - `motion-test`: `failures=0`
    - `contact-test`: `errors=0`
    - `fit-test`: `failures=0`
    - `wardrobe-test`: `passed=4907 failed=0`
    - `dynamics-test`: `checked=8838 failed=0`
    - `qa-test`: `checked=48 failed=0`
    - `anime-light-test`: `tracked=4/4 checked=36 failed=0`
  - Đo QA & đối chứng: `shorekeeper` (`104.176` tris, `168.0 cm`, `foot_mm=1.28`), `upgrade-control-wolf` (`176.0 cm`, `foot_mm=1.4`).
  - **Ảnh kiểm chứng GPU (RTX 3060):**
    - [Cận cảnh 5 tư thế bàn tay 5 ngón khớp rời](../../results/shorekeeper-review/humanoid-hands.png) (`Idle`, `Cast`, `Guard` nắm đấm, `Salute` mở phẳng, cầm kiếm `saber`).
    - [Bảng 7 góc toàn thân trên rig 80 xương](../../results/shorekeeper-review/upgrade-sheet.png).
- **Giới hạn còn lại / bước kế tiếp (Nấc 2–4):**
  - 4 xương tùy chọn còn lại trong `SkeletonProfileHumanoid` (`UpperChest`, `LeftEye`, `RightEye`, `Jaw`) không tách thành xương vì Aster dùng 1 xương `Chest` và morph/shader mắt–hàm (`mix_expression`).
  - Các mảnh tay áo dài hoặc giày cũ vẫn đang giữ trọng số cũ (tương thích 100%), chưa gắn thêm trọng số `Toe` lên từng đôi ủng rời.
  - Bước tiếp theo phù hợp là **Nấc 2** (nâng cấp Spring Bone tóc/váy có collider đùi–thân, Head/Eye Look-At và đồng bộ biểu cảm mặt theo từng animation).
