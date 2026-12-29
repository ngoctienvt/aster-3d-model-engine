# Độ giống khuôn mặt trên Three.js

**Đã sửa và kiểm tra lại bộ sinh. Nhận diện và mỹ thuật còn chờ người chấm.** Ngày 29/12/2026. Xem [ảnh trước và sau](../../.build/character-1301/portrait-final/comparison.png), [biểu cảm](../../.build/character-1301/portrait-final/angles.png) và [kết quả đo](../../.build/character-1301/portrait-final/review.json).

## Ba mẫu Aster

| Nhân vật | GLB trước | Sau tự khớp | Bản chọn | Mức chỉnh riêng |
|---|---:|---:|---:|---|
| [Liên](../../.build/character-1301/results/lien/viewer.html) | 0,03543 | 0,02423 | 0,02423 | Dùng phương án 1 |
| [Tùng Lâm](../../.build/character-1301/results/tung-lam/viewer.html) | 0,12304 | 0,04104 | 0,04024 | Chỉnh hai thông số mũi trên [Tùng](../../.build/character-1301/results/tung/viewer.html) |
| [Nguyệt Minh](../../.build/character-1301/results/nguyet-minh/viewer.html) | 0,06472 | 0,05586 | 0,05009 | Chỉnh năm thông số mắt trên [Nguyệt](../../.build/character-1301/results/nguyet/viewer.html) |

NME là sai số trung bình có trọng số của 28 mốc, chia cho khoảng cách hai mắt. Giá trị thấp hơn cho thấy mốc gần hơn. Đây không phải phần trăm giống nhân vật. Đã dựng lại GLB cũ từ `blind-face`, `blind-full`, `blind-bust` bằng cùng camera, đèn và biểu cảm với lượt mới. Vì biểu cảm dùng khi so khác lần trước, số nền có thay đổi so với [phiếu cũ](review-261228-1922-three-step15.md). Các mẫu này đã dùng hiệu chỉnh.

Mỗi thư mục kết quả có `viewer.html`, `report.json` và `v1/character.glb`. Công thức, lưới và bản đồ riêng nằm trong [characters](../../.build/character-1301/characters/) theo cùng tên. Bản gốc được giữ nguyên. Để quay lại lựa chọn trước khi chỉnh, mở thư mục của tên cha. Việc đổi công thức không cần thay GLB gốc.

## Sửa ở nguồn

- **Hàm và cằm.** Mốc mắt khớp trong khi đường viền dưới má bị vuông. [Bộ đo đường viền](../../forge/anime_contour.py) đo theo cặp trên ảnh gần chính diện, bỏ qua vùng thiếu dữ liệu. [Bộ khớp](../../forge/anime_features.py) và [lưới mặt](../../forge/three_face.py) điều khiển riêng độ cong, độ nhọn, chiều dài. Sai số viền Liên giảm từ 0,06290 xuống 0,01626.
- **Chân mày, mắt và môi.** Tổ hợp mí hẹp từng khiến cả khuôn mặt rơi về mẫu trung tính. Giờ có lượt thử giảm độ ép mí trong khi giữ hàm và môi. [Nét chân mày](../../forge/anime_brows.py) dùng chiều dài và bề dày mực hai phía khi đủ rõ. Hình vẽ bám mặt sau biến dạng. Kiểm tra hướng tam giác trước khi nhận phần chỉnh. Môi sẫm và khẩu hình được ước lượng riêng.
- **Phần bao quanh mặt.** Thêm tóc quấn và tóc rủ, chỉnh gốc râu, trâm, cổ áo và sắc vải. Đổi góc **Sau lưng** cũng đổi ảnh thu nhỏ khi các phương án chủ yếu khác dải vải phía sau. Không sửa trực tiếp GLB hay bộ rig.

## Tái hiện

Chạy tại gốc nguồn đã cài các phụ thuộc của [hướng dẫn](../../docs/agent-guide.md). Dùng các tên mới dưới đây. Các ảnh đầu vào ở máy này nằm trong `.build/step15-inputs`. Thay đường dẫn nếu chuyển máy.

```powershell
py forge/anime-design.py --name lien-test --image .build/step15-inputs/img01.png --seed 401
py forge/anime-design.py --name tung-test --image .build/step15-inputs/img02.png --seed 402
py forge/anime-design.py --name nguyet-test --image .build/step15-inputs/img03.png --seed 403
py forge/anime-design.py --name tung-lam-test --from tung-test --pick 1 --redo nose --lock eyes,mouth,jaw,hair --set NoseDrop=1.0 --set Bridge=0.68
py forge/anime-design.py --name nguyet-minh-test --from nguyet-test --pick 1 --redo eyes --lock nose,mouth,jaw,hair --set Eyes=-0.68 --set Almond=0.63 --set EyeTilt=0.22 --set Sockets=0.99 --set Spacing=0.29
```

Các lượt tự sửa giới hạn bốn lần. Sau đó thử riêng [4 cách chỉnh mũi](../../.build/character-1301/results/tung-study/scores.json), [5 cách chỉnh mắt](../../.build/character-1301/results/nguyet-study/scores.json) và [7 biến thể lân cận](../../.build/character-1301/results/nguyet-eye/scores.json) trên hai ca hiệu chỉnh. GLB xuất lại trùng từng byte với mẫu đã đo. Sai số riêng vùng mắt Nguyệt từ 0,03602 lên 0,04476 sau tự khớp, sau chỉnh còn 0,03670. Vùng mũi Tùng còn 0,11176, ảnh gốc chỉ cách nhau khoảng 26 pixel giữa hai mắt. Hình dáng trâm và tóc mai còn khác ảnh.

## Thử lại và giới hạn

- [Bản ghi trước khi thử](../../.build/character-1301/portrait-final/freeze.json) gồm 261 tệp mã và tài nguyên, kèm danh mục và băm mô hình đo. [Dấu hiệu đăng ký trước](../../.build/character-1301/portrait-final/before.json). Ba ca từng dùng chỉnh chân mày trong `face-review` đã chuyển sang nhóm hiệu chỉnh, tách khỏi lượt này.
- Bốn ảnh được ẩn tên, dùng seed 6083, không truyền preset. NME sau tự khớp lần lượt 0,02560, 0,03593, 0,02982 và 0,05162. Ba chân dung cùng họ tranh Aster. Ảnh chibi cỡ 240 × 320 từng thấy ở dạng thu nhỏ khi chọn bộ ảnh, chưa dùng hiệu chỉnh. [Mẫu này](../../.build/character-1301/results/proof-d/viewer.html) bị nhận thành bán thân, lệch tỷ lệ đầu với người, trâm và quạt. Không tính là đạt toàn thân. Dùng [bảng ghép ẩn tên](../../.build/character-1301/portrait-final/match.png). [Bốn lưới mặt](../../.build/character-1301/results/portrait-matching/checks.json) giữ nguyên khi thay đồng loạt tóc, màu mắt, áo và đèn.
- [Log lần cuối](../../.build/character-1301/portrait-final/) có 8 kiểm thử tạo hình, 5 kiểm thử chân dung, 19 kiểm thử Node đều qua. 256 danh tính kiểm hình học cũ và 401 hướng ánh sáng. Bộ chân dung thử 80 tổ hợp gồm biên, có ghi cảnh báo khi cần hạ mức biến dạng để bảo toàn hướng tam giác.
- 44 tổ hợp đối chứng, đổi đồ và seed không cảnh báo. Trở về trung tính sai 0 pixel, sai lệch sàn lớn nhất 1,7163 mm. Khóa `proof-a/v2` giữ nguyên từng byte, đổi tóc giữ nguyên băm lưới và morph mặt. 71 GLB trong phép kiểm chính và hai GLB chọn riêng đều qua kiểm định. 10 viewer qua 5 kích thước, thử tải và mở lại tệp ngoại tuyến. Dùng Chrome WebGL2 trên RTX 3060. Chưa kiểm thử gameplay trên điện thoại, va chạm vải toàn bộ khung hình hay duyệt của con người. Chỉ thử Three.js.
