# Từ một yêu cầu tới scene Godot 4.8

Đọc [mục đích và giới hạn](README.md) trước. Lệnh dưới đây dùng cùng một phiên PowerShell ở thư mục chứa `godot`, `forge` và `release`. Mã `kiem-tra-soi` dành riêng cho ví dụ. Chọn mã mới cho việc thật vì lệnh ghi vào đúng thư mục theo mã.

**Đường ngắn nhất** cho một nhân vật mới là khởi tạo ở mục 1, thử nhu cầu ở mục 2, sửa từng điểm theo mục 3 rồi xuất ở mục 4. Nếu đã có scene cùng bộ tài nguyên, đi thẳng đến mục 5.

## 1. Chọn bản chạy

**Xem nhanh trên Windows.** Mở [Aster Atelier](../release/Aster-Atelier.exe), chọn mẫu hoặc bấm **Tạo từ mô tả hoặc ảnh**. Bấm **Tách lớp** để xem các mảnh. Khi lưu, hộp thoại cho biết thư mục thực tế. Bản EXE lưu trong thư mục dữ liệu Godot của tài khoản, thông thường là `%APPDATA%\Godot\app_userdata\Aster Atelier\outfits`. Bản EXE giữ nguyên mã và tài nguyên tại thời điểm đóng gói.

**Agent làm việc với mã nguồn.** Dùng Godot 4.8 bản console. Trên máy khác, đặt biến môi trường phiên `GODOT_48` bằng đường dẫn tuyệt đối tới tệp thực thi. Đường dẫn mặc định sau phù hợp với máy phát triển Windows hiện tại.

```powershell
$G = $env:GODOT_48
if (-not $G) {
    $G = Join-Path $HOME 'Desktop\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64_console.exe'
}
if (-not (Test-Path -LiteralPath $G -PathType Leaf)) { throw 'Đặt GODOT_48 trước khi chạy' }
$Version = & $G --version
if ($LASTEXITCODE -ne 0 -or $Version -notmatch '^4\.8\.') { throw "Cần Godot 4.8, tìm thấy $Version" }
$Raw = & $G --headless --path godot -- --catalog
if ($LASTEXITCODE -ne 0) { throw 'Không đọc được danh mục' }
$Catalog = $Raw | Select-Object -Last 1 | ConvertFrom-Json -ErrorAction Stop
$Catalog.presets.PSObject.Properties.Name
$Catalog.presets.wolf.outfit
```

Chỉ lấy khóa cần dùng, ví dụ `$Catalog.slots.weapon` hoặc `$Catalog.dyes`. Xem cú pháp nhanh bằng `& $G --headless --path godot -- --help`. Tài nguyên có sẵn nên không cần chạy Blender hay dựng lại toàn bộ lưới để đổi màu, thay đồ hoặc chọn nét mặt. Khi thay đổi bộ sinh Python, xem [cách dựng lại](improve-engine.md).

## 2. Thử nhanh một đầu vào

Giữ cờ Godot phía trước dấu `--` và tham số của Aster phía sau. Tên bắt đầu bằng chữ thường ASCII, tối đa 48 ký tự, các ký tự còn lại dùng chữ thường, số hoặc gạch nối. Tránh tên thiết bị Windows. Chọn đúng một nguồn đầu vào.

```powershell
$Case = 'kiem-tra-soi'
$Source = @('--text', 'Sói tuyết cao 176 cm, khăn quàng đỏ, dao găm')
& $G --headless --path godot -- --qa $Case @Source
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra đầu vào và số đo' }
$Report = Get-Content -LiteralPath "logs/qa/$Case/report.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$Report.input.outfit
$Report.input.proportions
& $G --path godot --resolution 448x448 --audio-driver Dummy -- --qa $Case @Source --focus overview
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra nhật ký render' }
```

Lệnh đầu đo mà không tạo ảnh. Đối chiếu `input` với yêu cầu trước khi dùng GPU. Trong ví dụ, kiểm tra `head=wolf`, `neck=scarf`, `weapon=dagger` và `Height=176`. Lệnh sau mở cửa sổ GPU và tự thoát. Đọc dòng `QA` và mở **chỉ ảnh được trả về** khi `images` lớn hơn 0. Mỗi lượt thay nội dung `report.json` của cùng mã. Lưu riêng bằng chứng cần so sánh trước khi chạy tiếp. Dừng bước phụ thuộc khi có lỗi script, shader, mã thoát khác 0 hoặc thiếu đầu ra mới.

| Nguồn | Khi dùng |
|---|---|
| `--text '…'` | Bắt đầu từ ý tưởng. Nêu loài, tuổi, chiều cao có đơn vị, tóc, trang phục và đồ cầm. Đối chiếu những gì thật sự được chọn trong `input`. Một từ không được hiểu có thể bị bỏ qua. |
| `--image $Image` | Dùng một tệp PNG, JPEG hoặc WebP cục bộ với đường dẫn tuyệt đối theo [vision.gd](../godot/agent/vision.gd). Ảnh dễ nhận khi chỉ có một nhân vật toàn thân, nền đơn giản và không che vũ khí. |
| `--preset wolf` | Tạo cấu hình chuẩn từ [danh mục](../godot/character/slots.gd) để thử lỗi có thể lặp lại. |
| `--recipe $Recipe` | Dùng đường dẫn tuyệt đối tới bản sao `recipe.json` cục bộ, tối đa 32 KiB theo [recipe.gd](../godot/agent/recipe.gd). Dùng khi thông tin trong ảnh bị khuất hoặc mô tả cho kết quả chưa đúng. |

Có thể thêm `--height 176` và `--seed 42` sau nguồn. Chiều cao tính theo cm, từ 60 tới 225. Seed là số nguyên từ 0 tới 2147483647, chỉ thay những nét chưa được gán. Seed không sinh ra loại vũ khí hay phom áo nằm ngoài thư viện. Với QA, đặt `--focus` sau các tùy chọn và `--force` cuối cùng nếu cần.

**Nếu đầu vào là ảnh**, thay hai dòng khai báo `$Case` và `$Source` ở trên bằng các dòng sau. Dùng ảnh mẫu để kiểm tra đường chạy. Đổi sang ảnh thật khi làm việc.

```powershell
$Case = 'kiem-tra-anh'
$Image = (Resolve-Path -LiteralPath 'results/ngoc-lan/front.png').Path
$Source = @('--image', $Image)
$Catalog.image_labels.PSObject.Properties.Name
```

So sánh `$Report.input.scores` và các món được chọn với chính ảnh. Một món trong `slots` có thể chưa có nhãn trong `image_labels`. Ví dụ, nếu ảnh là sói và bộ nhận dạng chưa có nhãn đầu sói, hãy dùng `$Source = @('--preset','wolf')` làm nền, rồi chỉnh bản sao công thức theo ảnh. Ghi rõ những gì suy ra từ ảnh và những gì đã chọn thủ công. Đừng lặp lại nhận dạng với nhiều seed để tìm một nhãn còn thiếu.

## 3. Vòng kiểm tra ít tốn ngữ cảnh

- Dùng cùng mã QA khi sửa cùng một nhân vật. `auto` chọn vùng theo thay đổi đã lưu. Dùng `face` cho mắt và mõm, `body` cho tỷ lệ, `hands` cho cầm nắm, `outfit` cho trang phục, `back` cho khăn và đuôi, `motion` cho tư thế, `overview` cho toàn thân. [Danh sách góc](../godot/agent/proof.gd) quy định nội dung từng ảnh.
- `measured` chỉ có số đo. `cached` dùng lại ảnh khớp đầu vào. `unchanged` đã render và không phát hiện thay đổi vượt ngưỡng. `review` cần xem ảnh. `failed` cần xem `issues`. Các trạng thái này không phải điểm thẩm mỹ.
- Khi có ảnh cũ, thay đổi nhỏ có thể trả cặp trước và sau của một ô. Đường dẫn `sheet` trong báo cáo dẫn tới toàn bộ tấm ảnh nếu cần xem ngữ cảnh. Ảnh cũ trong thư mục có thể thuộc lượt khác. Đọc `summary` của lượt hiện tại.
- Khi tiếp quản ca cũ với `images=0`, mở `sheet` của lượt GPU nếu chưa từng xem ảnh hoặc cần duyệt. `--force` bắt render lại, vẫn có thể trả `unchanged` và 0 ảnh mới. Sau khi sửa thành phần ngoài [danh sách theo dõi](../godot/agent/compare.gd), chọn rõ vùng cần xem và thêm `--force`.
- `height_cm` là chiều cao theo công thức. Đọc `metrics.skull_error_mm` để biết sai lệch đỉnh sọ, `metrics.top_with_ears_cm` để biết đỉnh tai sói và `foot_mm` để biết sai lệch lớn nhất của điểm chạm sàn thấp nhất. Xem [phép đo](../godot/agent/pose-meter.gd) trước khi diễn giải kết quả.
- Chụp ảnh lớn khi cần kiểm tra chi tiết thật hoặc bàn giao. QA đo tiếp đất và chiều cao, không tự phát hiện hết xuyên vải, sai giải phẫu, trượt chân theo chiều ngang hay lỗi vật liệu. Phải xem cả chuyển động thật.

## 4. Bàn giao và tái hiện

```powershell
& $G --path godot --resolution 900x1100 --audio-driver Dummy -- --name $Case @Source
if ($LASTEXITCODE -ne 0) { throw 'Xuất nhân vật thất bại' }
$Recipe = (Resolve-Path -LiteralPath "results/$Case/recipe.json").Path
& $G --headless --path godot -- --qa $Case --recipe $Recipe
if ($LASTEXITCODE -ne 0) { throw 'Không tái hiện được công thức' }
& $G --path godot --resolution 448x448 --audio-driver Dummy -- --qa $Case --recipe $Recipe --focus face
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra ảnh khuôn mặt' }
```

Với dự án nguồn, tìm `ASSEMBLY_OK` và thư mục `results/<tên>/`. Bản có GPU xuất `front.png`, `portrait.png`, `back.png` cùng `character.tscn` và `recipe.json`. Chạy `--name` với `--headless` khi chỉ cần scene và công thức. Tham số QA không xuất scene.

Khi sửa công thức, giữ cấu trúc `outfit`, `dyes`, `proportions`. Dùng ID từ danh mục, màu RGB sáu chữ số và sửa chiều cao tại `proportions.Height`. Dùng chuỗi trống khi ô đó cho phép tháo. Chọn tuổi và miền giá trị theo [Stature.compatible](../godot/character/stature.gd), giữ trang phục của trẻ trong `child_choices`. Trường thống kê do bộ xuất tính lại. Nếu dùng chiều cao hoặc seed tùy chọn, thêm vào `$Source` ngay từ đầu để QA và xuất dùng chung tham số.

**Kết thúc một lượt.** Lưu cùng nhau yêu cầu gốc được phép giữ, công thức, scene và phiên bản tài nguyên. Trường `engine` trong công thức chỉ phiên bản Godot. Để đối chiếu gói, dùng `Get-FileHash -LiteralPath 'release/Aster-Godot-4.8.zip'`. Trả đường dẫn, ảnh thật, kết quả đã kiểm tra, điểm còn lệch và cải tiến có thể dùng cho model sau. Chỉ dùng headless thì ghi rõ chưa duyệt hình ảnh.

## 5. Đưa vào game

Gói này chứa nhân vật lắp rời và cảnh mẫu. Để thử nhanh, tạo dự án 3D trống trong Godot 4.8 Forward+ rồi làm như sau.

1. Giải nén [gói Godot](../release/Aster-Godot-4.8.zip) cùng phiên bản với EXE vào thư mục chứa `project.godot`. Kiểm tra có `res://character/wardrobe.gd` và `res://aster-examples/soi-tuyet/character.tscn`. Nếu dùng bản nguồn mới sửa, lấy cả [thư mục character](../godot/character/) cùng phiên bản với scene. Không chép đè một thư mục trùng tên của dự án khác.
2. Tạo màn chơi có Node3D, Camera3D nhìn từ phía +Z về nhân vật và DirectionalLight3D. Kéo scene mẫu vào màn chơi. Với nhân vật riêng, chép `character.tscn` đã lưu vào thư mục riêng dưới `res://` rồi kéo vào. Chỉ chép mỗi scene sẽ thiếu tài nguyên. `recipe.json` dùng lại với engine để tạo biến thể.
3. Gọi biến tham chiếu tới node gốc của nhân vật là `actor`. Sau khi node vào cây, thử `actor.play_clip("Walk")`, `actor.equip("weapon", "saber")` và `actor.equip("neck", "")` để tháo khăn. Kiểm tra từng lời gọi trả về `true`. Xem ID trong `res://character/slots.gd`. Các clip đi tại chỗ, game quản lý dịch chuyển và va chạm. Trục đứng là +Y, mặt hướng +Z, một đơn vị là một mét.
4. Quay camera, thử thay đồ khi đi và kiểm tra lúc mở lại scene gốc. Nếu muốn giữ thay đổi lúc chơi, game cần lưu lựa chọn và áp dụng lại. Nếu scene cũ thiếu xương sau khi thay rig, dùng công thức để xuất scene mới cùng gói mới. Không sửa tay chỉ số xương trong scene.

Khi thiếu khả năng hoặc gặp lỗi lặp lại, tiếp tục tại [quy trình cải tiến](improve-engine.md).
