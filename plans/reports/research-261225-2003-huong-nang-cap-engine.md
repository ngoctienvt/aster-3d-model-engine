# Hướng nâng cấp engine: các cách đã có và lựa chọn

Ngày 25/12/2026. Máy đích: RTX 3060 12 GB, Windows, Blender 5.2.2, Godot 4.8.
Mục tiêu: agent tự tạo model game chất lượng cao, đa dạng, quota thấp. Điểm hiện tại khoảng 5,4/10.

## Kết luận

Không có một công cụ nào làm được tất cả. Nên giữ engine làm trung tâm và cho ba nguồn tạo hình đi qua cùng một cổng xử lý (giảm lưới, UV, bake, gắn xương, kiểm tra):

1. **Mã có tham số** cho vật cứng: vũ khí, giáp, đồ vật. Đã thử với rương và rìu.
2. **Thư viện sẵn có** cho người: các mảnh hiện tại được bake lại, cộng hoạt ảnh CC0.
3. **AI tạo 3D từ ảnh, chạy trên máy** cho hình hữu cơ lạ: quái vật, tượng. Chưa thử.

## Bằng chứng theo từng điểm yếu

### 1. Agent dựng hình bằng mã

| Nguồn | Kết quả được báo cáo | Áp dụng |
|---|---|---|
| [3DCodeBench](https://arxiv.org/abs/2606.01057) | Lỗi chủ yếu do gọi sai API; model dựng được vẫn hay có mảnh rời hoặc lơ lửng. Sửa nhiều lượt có ích. | Chỉ cho agent gọi `kit.py`. Thêm phép đo mảnh lơ lửng. |
| [aDSL](https://arxiv.org/abs/2608.17975) | Mô hình ngôn ngữ làm tốt hơn với quan hệ không gian so với tọa độ tuyệt đối. | Thêm hàm "đặt lên", "căn giữa", "lặp đều quanh". |
| [3DCodeEdit](https://arxiv.org/abs/2610.38231) | Trung bình 17 mô hình chỉ sửa đúng 37%. Người duyệt riêng, mô tả ảnh khác yêu cầu ở đâu, có ích hơn tăng mức suy luận. Người duyệt cần nhìn giỏi, không cần sửa giỏi. | Tách bước duyệt ảnh ra một lượt riêng, có thể dùng model rẻ hơn. |
| [Decompile to Learn](https://arxiv.org/abs/2612.11310) | Chắt lọc kinh nghiệm thành kỹ năng dùng lại nâng điểm chất lượng của một mô hình từ 61,63 lên 69,99 trên 30 bài. | Sau mỗi món, ghi lại cách làm và cách kiểm tra. |

### 2. AI tạo 3D từ ảnh

| Lựa chọn | Giấy phép | Máy 12 GB | Đánh giá |
|---|---|---|---|
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | MIT; thư viện phụ nvdiffrast và nvdiffrec có giấy phép riêng | Bản gốc yêu cầu 24 GB và mới thử trên Linux. Một [workflow ComfyUI](https://civitai.com/models/3050458) báo chạy trên RTX 3060 12 GB, đỉnh 10,6 GB, khoảng 5,5 phút, một lần chạy. | **Chọn để thử** |
| [Hunyuan3D 2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) | Không áp dụng ở EU, Anh, Hàn Quốc; cấm dùng cả kết quả ở đó | Hình 10 GB, texture 21 GB | Loại nếu định bán game toàn cầu |
| [Tripo API](https://platform.tripo3d.ai/docs/billing) | Theo gói trả phí | Chạy trên mạng | Dự phòng. Trang giá ghi gắn xương 0,25 USD, mỗi hoạt ảnh 0,10 USD |
| [Meshy API](https://docs.meshy.ai/en/api/pricing) | Theo gói | Chạy trên mạng | Dự phòng. Ảnh sang 3D kèm texture 2K tốn 30 credit |

Lưới do AI tạo thường dày và không theo hướng cơ, nên vẫn phải đan lại trước khi cử động. Công cụ đan lại: [AutoRemesher](https://github.com/huxingyi/autoremesher), theo [CG Channel](https://www.cgchannel.com/2026/07/get-free-retopology-tool-autoremesher-and-its-blender-bridge/) là miễn phí, giấy phép MIT, có bản Windows. Mặt và khớp của nhân vật chính vẫn có thể cần chỉnh tay.

### 3. Gắn xương

- [UniRig](https://github.com/VAST-AI-Research/UniRig): MIT, cần ít nhất 8 GB VRAM, nhắm tới người, thú và vật thể. **Chọn để thử.**
- [SkinTokens](https://github.com/VAST-AI-Research/SkinTokens): bản kế nhiệm, MIT, nhưng cần ít nhất 14 GB. Máy hiện tại không đủ theo yêu cầu chính thức.
- Với người, giữ bộ xương hiện có. Không cần AI.

### 4. Hoạt ảnh

- [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) có hơn 120 clip và [bản 2](https://quaternius.com/packs/universalanimationlibrary2.html) hơn 130 clip. CC0, có hỗ trợ Godot. **Chọn đầu tiên.** Cần kiểm tra bản tải miễn phí gồm bao nhiêu clip.
- [Kimodo](https://github.com/nv-tlabs/kimodo) tạo chuyển động từ chữ. Cần khoảng 17 GB, nhưng có tùy chọn chuyển phần đọc chữ sang CPU cho card nhỏ. Để sau.
- [HY-Motion 1.0](https://arxiv.org/abs/2512.23464): bản nhẹ được báo cần 24 GB. Loại.
- Cả hai nguồn trên chỉ dành cho dáng người. Thú bốn chân vẫn chưa có lời giải tốt trong lần tìm này.

### 5. Hình ảnh nhân vật

- [Guilty Gear Xrd](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) là tài liệu gốc về đổ bóng anime có kiểm soát. Hướng chung: chỉnh pháp tuyến ở mặt và để họa sĩ điều khiển vùng bóng.
- Trên Godot có [cổng MToon](https://github.com/V-Sekai/godot-vrm) và [Complete Cel Shader](https://godotshaders.com/shader/complete-cel-shader-for-godot-4/) để tham khảo cách kết hợp toon với độ nhám, kim loại.
- [MPFB](https://github.com/makehumancommunity/mpfb2): mã GPLv3 nhưng tài sản cơ thể là CC0. Hữu ích nếu chọn hướng tả thực hoặc cần thêm dáng người.

## Bổ sung: những gì đã có sẵn trên máy

Chỉ khảo sát, chưa tạo ảnh hay model mới nào.

| Thứ có sẵn | Bằng chứng | Vai trò đề xuất |
|---|---|---|
| `E:\GameAssetStudio` (MIT) | Công cụ 2D, 126 lệnh MCP, tạo và sửa ảnh theo ảnh mẫu. Nhật ký trên RTX 3060: 51–178 giây/ảnh. Mã 3D duy nhất nằm trong bản ComfyUI đi kèm, không nối vào studio; không có model 3D đi kèm. | Vẽ ảnh thiết kế nhiều góc, icon, VFX, âm thanh |
| Tình trạng GameAssetStudio | Chưa chạy được: lối tắt Docker trỏ vào `D:\GameAssetStudio` đã không còn; môi trường Python riêng thiếu 23 gói. Model ảnh (~39 GB) vẫn còn. | Phải sửa trước khi dùng |
| Trellis Studio, bản [trellis.cpp](https://github.com/pwilkin/trellis.cpp) (MIT) hoặc tương tự | Nhật ký 24/10/2026 trên chính RTX 3060 này: xong một model ở mức 1024, 297.994 tam giác, texture 2048, 806 giây. Thư mục `E:\Trellis` chứa máy chủ và model nay không còn. | Tạo hình hữu cơ, sau khi tải lại |
| `D:\Animation 3D\kimodo-qwen-adapter` | README báo giảm VRAM của Kimodo từ 17,2 xuống 2,43 GB. Có 3 nhân vật đã xuất kèm clip Stand, Walk, Attack, Spell, Death. | Thay nhận định "Kimodo để sau": dùng cho hoạt ảnh riêng |
| `D:\3D Geomeshy\GeoMeshy` (MIT) | Dựng model bằng mã. File rồng, pháp sư, paladin không có ảnh texture và không có xương; paladin 820.884 tam giác. | Tham khảo hàm dựng hình, không dùng thẳng file |

Tham khảo thêm: [TRELLIS-Studio của yoslo59](https://github.com/yoslo59/TRELLIS-Studio) (MIT) gộp TRELLIS.2, UniRig, hoạt ảnh và MCP, có bộ cài Windows. Tác giả báo một số chế độ đã thử trên card 12 GB. Chưa kiểm tra trên máy này; file cài không có chữ ký số.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Quyết định |
|---|---|---|---|
| A. Tự viết hết trong engine | Chủ động, lặp lại được | Chậm, yếu ở hình hữu cơ | Không |
| B. Dùng AI tạo 3D cho mọi thứ | Đa dạng nhanh | Lưới phải dọn, phong cách lệch nhau, khó tách món để thay đồ | Không |
| C. Kết hợp qua cổng chung | Mỗi việc dùng nguồn hợp nhất, đổi nguồn được | Phải làm cổng tốt | **Chọn** |

## Lộ trình đề xuất

Điểm là ước lượng, dùng cùng trọng số với lần chấm đầu. Mỗi bước có cửa dừng.

| Bước | Việc | Cửa đạt | Điểm |
|---|---|---|---|
| 1 | Báo từ không hiểu, từ chối ngoài phạm vi; bộ 20 yêu cầu cố định, ghi token và kết quả | 0 kết quả sai mà báo thành công | ~5,9 |
| 2 | Nối rương, rìu vào engine; hàm quan hệ; đo mảnh lơ lửng; lượt duyệt ảnh riêng | 5 món mới, mỗi món tối đa 3 lượt dựng | ~6,4 |
| 3 | Lấy mảnh giáp hiện có làm bản chi tiết, bake xuống lưới nhẹ, vật liệu lai anime và PBR | Một bộ giáp giảm ít nhất 60% tam giác, đẹp hơn khi so ảnh giấu tên | ~7,1 |
| 4 | Chuyển hoạt ảnh Quaternius sang bộ xương hiện có | 12 clip, chân trượt và xuyên đồ trong ngưỡng | ~7,4 |
| 5 | Thử TRELLIS.2, AutoRemesher, UniRig với một con thú | Vào được Godot và cử động; nếu không đạt sau một ca thì dùng API trả phí hoặc bỏ | ~8,0 |

Bước 3 tận dụng được nhiều nhất: các mảnh 10–40 nghìn tam giác hiện tại đủ chi tiết để làm nguồn bake.

## Rủi ro và điều chưa biết

- Phiên này chưa chạy TRELLIS.2, UniRig, AutoRemesher hay chuyển hoạt ảnh. Riêng TRELLIS có nhật ký một lần chạy xong trên máy này, nhưng không còn file kết quả để đánh giá chất lượng.
- Số liệu 12 GB của ComfyUI đến từ một người dùng, một lần chạy.
- Một số so sánh giữa các dịch vụ trả phí đến từ blog, chỉ dùng để tham khảo.
- Kết quả các bài arXiv là do chính tác giả báo cáo.

## Câu hỏi còn mở

1. Phong cách: đề xuất anime cao cấp với vật liệu PBR cho giáp và vũ khí. Cần chủ dự án xác nhận trước bước 3.
2. Game có bán ở EU, Anh, Hàn Quốc không? Nếu có thì loại hẳn Hunyuan3D 2.1.
3. Có chấp nhận chi phí API nhỏ cho mỗi quái vật nếu bản chạy trên máy không đạt không?
