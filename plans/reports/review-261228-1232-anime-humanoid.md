# Đánh giá bản 80 xương và khả năng sinh nhân vật anime

**Ngày 28/12/2026 · Trạng thái còn mở.** Đánh giá độc lập theo [lộ trình đề xuất](../261228-1232-anime-character-generation/plan.md). Dùng bản sao của dự án nguồn, không sửa engine, không bake lại thư viện và không ghi đè model hay bản phát hành.

**Kết luận.** Rig dùng được với thư viện hiện hành. Trước khi coi nấc 1 hoàn tất cho chuyển động bên ngoài, cần xử lý đụng độ giữa track ngón tay và Grip, các track thiếu một bên và bộ tên Godot. Để tạo nhiều nhân vật, ưu tiên nhận diện đầu vào, khóa khuôn mặt và tự kiểm độ vừa của tóc, mũ, trang phục.

## Phạm vi và bằng chứng

- Godot 4.8 stable, Forward+, RTX 3060. [Dấu vết 227 tệp](../../results/shore-audit-1228/snapshot.json) gồm mã và tài nguyên chính đã đối chiếu. Mốc gốc là [báo cáo rig](rig-261228-1228-humanoid-80-bones.md). Bản đang chạy dùng 80 xương, khác bản 44 xương ở [lượt nâng cấp trước](model-261228-1215-tide-body-shader-upgrade.md).
- [Ảnh đầu vào](../../results/shorekeeper-review/reference.png) trùng từng pixel RGB với ảnh đính kèm 882 × 496. Chỉ thấy đầu, cổ, phần vai và một phần bàn tay. Không thể xác nhận lưng, váy, giày hoặc tỷ lệ toàn thân từ góc này.
- [Công thức và báo cáo chụp 14 ảnh](../../results/shore-audit-1228/final/report.json) · [Toàn thân trước và sau](../../results/shore-audit-1228/outfit.png) · [Khuôn mặt](../../results/shore-audit-1228/final/portrait.png) · [Biểu cảm](../../results/shore-audit-1228/faces.png) · [Cảnh chạy](../../results/shore-audit-1228/final/motion3.png). Ảnh cũ chỉ làm mốc đối chiếu. Ảnh chuyển động lấy ở 28% từng clip, không chứng minh mọi khung đều ổn.
- **Quan sát mỹ thuật.** Ở chính diện, đường mắt, miệng và cằm khá gần ảnh mẫu. Cằm và má tạo góc rõ hơn, bóng mũi thành vệt khá thẳng. Hai lọn dài trước vai dày, ít thuôn. Nẹp vai dựng thành hai mép cứng thay vì xòe mềm như ảnh gốc. Chuyển sắc da ở đùi và đầu gối rõ hơn bản cũ. Phần vải và kim loại trên thân vẫn có độ bóng khá giống nhau. Mặt sau đọc được các mảng xanh bạc và đuôi váy. Đây là nhận xét nhìn ảnh, không phải điểm tương đồng.

## Vấn đề cần ưu tiên

### 1. Bàn tay biến dạng khi clip nhập đã có đủ track ngón

[Đối chứng cùng một tư thế](../../results/shore-audit-1228/grip-comparison.png) · [Kết quả từng khớp](../../results/shore-audit-1228/rig-probe.json) · [Log GPU](../../results/shore-audit-1228/probe-gpu.log)

- **Cần** bàn tay bám cán kiếm, giữ chuyển động của tay rảnh. **Thấy** khi gắn `saber`, `GripR = 1` và khớp `Index1R` vẫn xoay 78,04° trong clip Quaternius `Idle_Loop` tại 30%. Đầu ngón bị bẻ ngược. Bỏ riêng track ngón, góc khớp trở về 0° và bàn tay ôm cán. Clip Idle cũ vẫn cầm đúng.
- **Ca một bên.** Giữ riêng track `Index1R` khi tay rảnh, góc nguồn 78,04° thành 10,45°. Sai lệch giữa hai quaternion là 69,40°. Giữ riêng `Index1L`, tay phải không nhận dáng thả lỏng và nằm ở 0° sau khi reset. Với `Idle → Guard` qua `play_clip`, trỏ phải đổi 38,24° ở bước đầu 1/60 giây.
- **Chỗ sửa.** [humanoid.gd](../../godot/character/humanoid.gd#L91) trả về ngay nếu có `Index1L` hoặc `Thumb1L`, trước khi xét Grip. Các trường hợp khác gán tư thế mặc định cho cả hai tay. Xử lý tay đang giữ đồ trước, giữ từng track đã nhập trên tay rảnh và chỉ bổ sung đốt còn thiếu. Kiểm tra [chuyển tư thế](../../godot/character/pose-blend.gd) cho ngón tạo bằng mã. [Mũi chân](../../godot/character/humanoid.gd#L128) cũng kiểm cả hai bên cùng lúc, cần thử riêng clip một bên.

### 2. Cầu xương Godot đã đúng, đường nhập GLB còn giới hạn

Godot báo 56 xương chuẩn, ánh xạ được 52. Không thiếu xương bắt buộc hoặc sai chuỗi tổ tiên giữa các xương đã ánh xạ. Bốn xương tùy chọn còn thiếu là UpperChest, LeftEye, RightEye và Jaw. [Kết quả nhập](../../results/shore-audit-1228/retarget-summary.json) cho thấy 84/84 clip Quaternius nhập lại qua [retarget.py](../../forge/retarget.py#L43) giữ nguyên 20 track cũ kể cả offset, thêm 30 track ngón và 2 track mũi chân. Cả 84 qua trình kiểm tra của [Action Baker](../../godot/tools/action-baker.gd). Trong 101 clip đã đóng sẵn của scene, không clip nào có track `Rig:Index1R`. Điều này giải thích vì sao bộ test chạy clip mặc định chưa lộ lỗi trên.

Thử giữ nguyên GLB Quaternius và chỉ đổi tên 51 xương tương ứng theo bản đồ Godot, bộ đọc Python báo `KeyError('Spine2')`. Nó chọn UAL khi có `pelvis`, còn lại dùng tên Mixamo cho thân. Nhánh tên Mixamo đọc được clip đầu trong phép đối chứng đổi tên. Đây là phép thử quy ước tên. Chưa thử tệp Mixamo thực, BVH, FBX, VRM hoặc toàn bộ đường nhập native của Godot.

### 3. Nhập ảnh và nhập tên cho ra hai nhân vật khác nhau

![So sánh ảnh, mô tả và tên](../../results/shore-audit-1228/input-comparison.png)

Cả ba cách đều qua QA kỹ thuật. [Ảnh gốc](../../results/shore-audit-1228/original.json) đi qua chế độ `flat`, gợi ý `tide`, chọn đầu `head`, tóc `bob`, kiếm `saber` và quạt `fan`. Điểm chọn kiếm là 0,994 dù không thấy kiếm trong ảnh. `--catalog` thiếu nhãn đầu anime, tóc anime-mist và mũ tide-veil trong `image_labels`. [recognise.gd](../../godot/agent/recognise.gd#L68) chỉ hạn chế một số đồ ngoài khung ở nhánh `studio`.

[Mô tả](../../results/shore-audit-1228/audit-1228-brief.json) “Nữ anime, tóc xanh băng, mắt tím, mũ bướm, váy trắng xanh viền bạc, vòng cổ bạc, cao 168 cm” chọn đúng loại đầu, mũ và màu mắt nhưng chọn tóc `anime-cascade` và để trống cổ. [Nhập tên](../../results/shore-audit-1228/audit-1228-name.json) lấy đúng preset. Kiểm tra nhận diện bằng các ảnh chưa dùng tạo preset, không lấy kết quả gọi theo tên làm điểm cho nhận dạng ảnh.

### 4. Mũ và tóc che ánh mắt ở góc hội thoại

![So sánh các góc](../../results/shore-audit-1228/eye-visibility.png)

[65 ảnh chẩn đoán](../../results/shore-audit-1228/angles/report.json) gồm 13 góc với màu thực và bốn điều kiện đo. Thay riêng màu bề mặt `anime-eye` ở bộ nhớ trong lượt đo, dùng UV2 phân biệt hai bên. Đếm pixel xanh hoặc đỏ trội trên 180, hai kênh còn lại dưới 80. Mẫu số là diện tích cùng góc khi ẩn riêng tóc và mũ, vẫn giữ mí và mặt. [Số liệu](../../results/shore-audit-1228/eye-area.json) gồm hai mắt riêng và tổng theo diện tích. Ở +35°, mắt gần mất chủ yếu do mũ, mắt xa mất chủ yếu do tóc. Kết quả chính diện 95,3%, −35° còn 75,0%, +35° còn 27,5%, +45° còn 8,5%. Đây là tỷ lệ bề mặt mắt nhìn thấy. Việc có đọc rõ ánh mắt hay không vẫn cần duyệt ảnh.

[Đổi đầu nhưng giữ tóc và bảng màu](../../results/shore-audit-1228/identities.png) cho thấy Yên, Mai và Shorekeeper có thể phân biệt qua hình mắt, hàm, cằm, miệng. Cùng mũ và tóc che mắt ở cả ba khi nhìn góc +35°. Chỉnh [mép mũ](../../forge/tide_veil.py#L45) và [mái](../../forge/mist.py#L8) trước khi thêm lớp xuyên tóc. Không có ảnh nghiêng gốc để khẳng định độ che là sai thiết kế. Đánh giá này ưu tiên khả năng đọc nét mặt khi đối thoại.

## Số đo và giới hạn

| Ca đo | Kết quả |
|---|---|
| [Shorekeeper](../../results/shore-audit-1228/qa.json) | 168 cm, 104.176 tam giác gần, lệch sàn lớn nhất 1,28 mm trên 144 mẫu Idle, Walk và Salute. Giảm 39,43% so với [mốc 171.984](../../results/shorekeeper-review/before-upgrade/headless.log). |
| [Yên](../../results/shore-audit-1228/anime-yen.json), [Mai](../../results/shore-audit-1228/anime-mai.json), [sói](../../results/shore-audit-1228/wolf.json) | Hai mẫu anime 163 cm và 1,25 mm. Sói 176 cm và 1,4 mm. |
| [Kiểm tra GLB](../../results/shore-audit-1228/verify.log) | 196 mảnh và 634 blend shape. Không dựng lại dữ liệu nguồn. |
| Kiểm thử Godot | [Rig 175](../../results/shore-audit-1228/humanoid-test.log), [mặc đồ 4.907](../../results/shore-audit-1228/wardrobe-test.log), [chuyển động phụ 8.838](../../results/shore-audit-1228/dynamics-test.log), [QA 48](../../results/shore-audit-1228/qa-test.log), [đèn GPU 45](../../results/shore-audit-1228/anime-light-test.log), [motion](../../results/shore-audit-1228/motion-test.log), [contact](../../results/shore-audit-1228/contact-test.log), [fit](../../results/shore-audit-1228/fit-test.log) đều đạt. |
| Trọng số | Body có trọng số cho ngón, twist và mũi chân. Giày tide-shoes dùng Foot và Knee. Tóc anime-mist và mũ tide-veil theo Head, Neck, Chest. Tà tide-stream theo Hips, Tail, Hem. Chỉ thêm mô phỏng cho chuỗi xương chưa gắn lên lưới sẽ không tạo được chuyển động mong muốn. |

[Đo hiệu năng](../../results/shore-audit-1228/measured.json) ở 1600 × 900, VSync tắt, nhân vật đi bộ, một đèn định hướng, không bóng đổ, không có bối cảnh hay hiệu ứng game. Mỗi cấu hình có ba lượt, bỏ 40 khung làm nóng rồi lấy 150 khung mỗi lượt. Bảng lấy trung vị của ba lượt. P95 là thời gian mà 95% khung trong mỗi lượt không vượt quá. Số primitive do bộ dựng hình báo gồm các lượt vẽ, khác số tam giác của lưới.

| Cảnh | Ngưỡng LOD | Primitive | Lệnh vẽ | GPU trung vị | Khung hình p95 |
|---|---:|---:|---:|---:|---:|
| 1 người, camera z = 2,46 m | 1 px | 152.484 | 65 | 0,386 ms | 0,860 ms |
| 1 người, camera z = 15 m | 1 px | 69.142 | 65 | 0,209 ms | 0,742 ms |
| 12 người, camera z = 6,5 m | 0 | 1.829.808 | 780 | 1,661 ms | 3,702 ms |
| [12 người, cùng góc](../../results/shore-audit-1228/measured-12-6-1.png) | 1 px | 1.362.350 | 780 | 1,435 ms | 3,750 ms |

LOD giảm 25,55% primitive trong cảnh 12 người. Lệnh vẽ giữ nguyên, p95 chưa cho thấy tăng tốc toàn khung. Chưa đủ căn cứ đặt giới hạn tam giác chung cho mọi nhân vật. Không dùng lượt đo đầu khi cửa sổ bị Windows thu nhỏ. Một số log headless trong môi trường giới hạn có thông báo không đọc được kho chứng chỉ hệ thống. Các bộ test nêu trên chạy lại sạch, không cần tải tài nguyên mạng.

## Tái hiện và phạm vi còn mở

Dùng bản sao Godot với đúng tài nguyên ở [snapshot](../../results/shore-audit-1228/snapshot.json). Chạy `--headless --path godot -- --qa <tên-mới> --preset shorekeeper`, sau đó thay nguồn bằng `--image` với đường dẫn tuyệt đối hoặc `--text` với mô tả trên. Thư mục QA và log phải riêng để giữ mốc. Với clip tay, chuyển hai GLB Quaternius nội bộ bằng `python -B forge/retarget.py .build/ual.glb .build/ual2.glb --out <thư-mục-thử>/retest.json.gz`. Dùng `Bake.build` cho `Idle_Loop`, so cùng khung sau khi bỏ hoặc giữ track ngón. Không ghi đè `forge/actions.json.gz`.

[Gói tái hiện cục bộ](../../results/shore-audit-1228/probes.zip) chỉ chứa script đo, không kèm model hoặc clip. Giải nén trong thư mục thử mới chứa bản sao `godot/`. Đặt `retest.json.gz` và tạo thư mục `capture/` cạnh `godot/`. Chạy lệnh ở thư mục thử. Thay `godot` đầu dòng bằng đường dẫn Godot 4.8 trên máy. Ví dụ dưới dùng PowerShell với `godot` đã thêm vào PATH. Dùng `eye-area.py` với Python có Pillow và NumPy.

```powershell
godot --path godot --audio-driver Dummy --resolution 680x600 --script "$PWD/palm.gd" -- final
godot --path godot --audio-driver Dummy --resolution 1058x595 --script "$PWD/angles.gd" -- final
python eye-area.py
godot --path godot --audio-driver Dummy --resolution 1058x595 --script "$PWD/variants.gd" -- final
godot --path godot --audio-driver Dummy --resolution 1764x992 --script "$PWD/portrait.gd" -- final
godot --path godot --audio-driver Dummy --disable-vsync --resolution 1600x900 --script "$PWD/measured.gd"
```

Bản thử độc lập đã tái hiện cùng số đo khớp tay và mặt nạ mắt ở +35°. Các probe ghi riêng trong `capture/`. Lưu thư mục này trước lượt tiếp theo nếu muốn đối chiếu.

Không có thay đổi cần hoàn tác trong scene, model hay mã nguồn. Chưa kiểm tra sản phẩm đóng gói, phần cứng tối thiểu, cảnh gameplay thật hoặc duyệt mỹ thuật cuối. Kết quả hiện tại là mẫu kỹ thuật có thể dùng để phát triển tiếp.
