# Bước 5. Giáp và trang phục mới

**Kết quả.** Yêu cầu "bộ giáp rồng" ra được bộ giáp mới, ôm đúng thân, tháo lắp được, không phải viết thuật toán riêng.

## Cách làm

Giáp được mô tả bằng vài phép dựng chung trên bề mặt thân: **tấm** (vùng trên thân đẩy ra một độ dày), **viền**, **lớp chồng** (vảy, phiến), **gai và sừng** theo đường, **hoa văn nổi** từ ảnh đen trắng, **dây và đinh**. Giáp rồng, giáp samurai và giáp sắt chỉ khác số liệu.

## Việc làm

- [ ] `props/gen/armor/`: các phép trên, viết bằng trường khoảng cách của thân người lấy từ `models/body.glb`. Dùng lại `props/kit.py` cho dây, đinh, viền.
- [ ] Khe hở tối thiểu với thân, chừa khớp cổ, vai, khuỷu, gối.
- [ ] Mảnh cứng bám một xương, mảnh nối bám hai xương. Đăng ký vào `slots.gd` theo [quy trình thêm mảnh](../../docs/improve-engine.md).
- [ ] Vải: nếp gấp theo điểm căng (vai, khuỷu, thắt lưng) bake vào normal. Thử GarmentCode với một chiếc áo, có cửa dừng trong [danh sách](reuse.md).
- [ ] Nhân vật thử: hiệp sĩ giáp nặng gồm mũ, vai, ngực, tay, chân, hoa văn nổi riêng.
- [ ] Đối chứng: giáp vảy rồng, chỉ đổi số liệu, không sửa mã.
- [ ] Với nữ pháp sư: vải nhiều lớp, ren bằng ảnh trong suốt, vật liệu xuyên sáng.

## Đạt khi

- Giáp rồng khớp bản vẽ theo ngưỡng bước 1, đủ số gai và hàng vảy trong danh sách kiểm.
- Xuyên thân ≤ 3 mm ở 144 tư thế mẫu và ở chiều cao nhỏ nhất, lớn nhất được hỗ trợ.
- Thu còn 64 px đen trắng, người duyệt không biết đề vẫn nhận ra "rồng" ở cả hai lần hỏi.
- Bộ thứ hai làm xong không đổi file nào ngoài số liệu.
