# Yên Chi — da và môi cận cảnh

- Tái hiện bằng results/yen-chi-lian/godot/recipe.json trong bản riêng có texture và trang phục của Yên Chi. Godot 4.8 stable Forward+, RTX 3060. Cùng Idle 0,77 s, camera 0,823 m. Xem [trước và sau](../../results/yen-chi-lian/comparison.png), [môi](../../results/yen-chi-lian/lips.png), [ánh sáng](../../results/yen-chi-lian/lighting.png).
- Má quá đều, môi trên bắt sáng dày. forge/lian.py chỉnh khối môi, rãnh tiếp xúc và nhân trung. forge/orbital.py chỉnh mí. godot/character/portrait.gdshader phân vùng độ nhám, vi địa hình, sắc da và rãnh môi. Ảnh sau thấy hạt da ở má và bóng môi trên hẹp hơn.
- QA face và motion báo review, tỷ lệ pixel thay đổi 6,869% và 0,421%, không phải điểm chất lượng. Replay 169 cm, 44 xương, 302378 tam giác gần, 144 mẫu, lệch chân tối đa 1,3 mm. Bảy ảnh project giao khớp từng pixel với bản thử. Jade không đổi, lian-control đổi 6,067%.
- Kiểm tra hình học môi bằng numpy trên 481 x 100 mẫu hữu hạn và đối xứng. Tại x = 0, 0,48, 0,8 cm độ nhô của khe môi thấp hơn hai bờ. Xem logs/lian/mouth-test.log. 78 GLB khớp bản dựng độc lập. Portrait, 48 QA và 2522 wardrobe không lỗi kiểm thử. Headless sandbox báo lỗi đọc kho chứng chỉ Windows. GPU chạy được.
- Còn vùng sáng nhạt trên nhân trung, mắt hơi cứng và da cổ đều màu hơn má. Chưa duyệt mỹ thuật hoặc đo hiệu năng trên máy đích khác.
