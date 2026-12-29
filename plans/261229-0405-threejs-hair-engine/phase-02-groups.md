---
phase: 2
title: "Nhận diện vùng tóc và chuẩn hóa cách điều khiển"
status: pending
priority: P1
dependencies: [1]
---

# Nhận diện vùng tóc và chuẩn hóa cách điều khiển

## Dòng dữ liệu

[Đọc lọn](../../forge/hairdeck_source.py) → chuẩn hóa theo đầu → gán vùng và vai trò → phép biến đổi tuyệt đối → [dựng lưới](../../forge/hairdeck_mesh.py). Giữ JSON HairDeck cũ bất biến. Tách thông tin bổ sung có phiên bản, kiểm tra hash nguồn. Tắt tính năng mới phải tái hiện đường cũ.

1. Kiểm tra hệ trục, đơn vị, hướng gốc/ngọn và phép fit. Quy đổi điểm về hệ đầu theo mốc trán, đỉnh, tai và gáy. Trái/phải quy ước theo ảnh chính diện, test với ảnh lật và đầu thay đổi tỉ lệ. Không fit hai lần.
2. Từ vị trí gốc, đường cong, hướng ngọn, độ dài và điểm gom, nhận diện mái, mai trái/phải, đỉnh, gáy, tóc thả, cụm buộc trái/phải. Cho phép phần không xác định. Ghi độ tin cậy và lý do. Không ép mọi kiểu có đuôi hoặc mọi lọn thuộc đúng một vùng khi chồng lớp.
3. Nhóm đường cong gần nhau theo gốc, hướng và khoảng cách dọc cung. Chọn lọn dẫn theo độ rộng và đóng góp đường bao. Gắn lọn phụ và tóc con theo quan hệ cha/con không chu trình. Không gộp qua ngôi hoặc hai điểm buộc. Dùng ID ổn định theo dữ liệu nguồn, không dùng số thứ tự riêng Vân Tước trong forge.
4. Lưu phiên bản, hash, ID, vùng, vai trò, độ tin cậy, khóa và ngoại lệ. Phát hiện hash sai, ID trùng/mất, vùng rỗng, dữ liệu không hữu hạn. Từ chối chỉnh khi nguồn đã đổi. Cho phép sửa theo vùng trong recipe riêng.
5. Nối cùng bộ đọc cho anime-design.py và characters/van-tuoc/build-model.py. Giữ --lock face, --lock hair, --from và --redo hair theo đúng đường hỗ trợ. Không bật mặc định khi đang phát triển.

## Qua bước khi

- [ ] Ảnh tô màu vùng ở trước, nghiêng và sau khớp nhãn kiểm thủ công. Báo số lọn sai, chưa rõ và ảnh hưởng tới lọn chính. Không tự di chuyển lọn chưa rõ.
- [ ] Đảo thứ tự input vẫn nhận đúng nhóm tương đương. Lưu rồi nạp lại, chạy hai lần với cùng tham số không biến dạng tích lũy. Có test lỗi hash, khóa và lọn ngắn.
