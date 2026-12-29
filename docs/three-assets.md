# Phụ kiện Marmor trong Three.js

Mở [Solaris](../results/solaris/viewer.html) bằng Chrome. Chọn **Phụ kiện** và **Động tác phụ kiện**. Thử đi bộ, chuyển từ Glide sang Fold rồi xoay ra sau. Đổi nhân vật hoặc đặt lại sẽ tháo phụ kiện. **Tải GLB** giữ nguyên nhân vật gốc. Các [GLB rời](../results/solaris/accessories/) có thể dùng trong game.

## Dựng bản mới

Từ gốc dự án, dùng môi trường Node và dependencies của `three/`. Chỉ bước dựng có `--assets` cần repo Marmor 0.8.0 ở `Marmor/` với CLI và WASM. Thư mục này bị Git bỏ qua. Dùng nguồn tin cậy. Bản HTML hoạt động offline, không chạy script Marmor của người xem.

Ví dụ cho thư mục kết quả mới `results/my-hero/v1/` đã có `character.glb` và `game.png`, chưa có `viewer.html` hay `accessories/`

```powershell
node three/preview.mjs my-hero v1 --assets=solar
node three/check-accessories.mjs my-hero v1
node three/check-viewer.mjs my-hero --solar
```

Hai lệnh kiểm tra trên dùng đúng bộ mẫu Solar. Bỏ `--assets=solar` và `--solar` để dựng và kiểm tra Studio thường, bỏ qua lệnh kiểm tra phụ kiện.

- Tạo bộ riêng trong [recipes/three-assets](../recipes/three-assets/solar.json). Mỗi mục có id duy nhất trùng tên tệp `.marmor`, nhãn, tên xương Aster, offset theo mét, rotation XYZ theo radian, scale dương và góc kiểm tra view. Mục đầu hiện khi mở. Truyền tên bộ qua `--assets=tên-bộ` với chữ thường ASCII, số và dấu gạch ngang.
- Marmor dựng hình theo Z lên. GLB xuất ra đã đổi sang Y lên. Các thông số lắp đặt trong JSON theo trục cục bộ của xương Three.js. Dùng `game_ready(engine="three", ...)` cho vật liệu bake, LOD và khối va chạm. Giữ tên hậu tố `_LOD0`, `_LOD1`, `_collision` cho đúng mục đích.
- [Bộ dựng](../three/compile-assets.mjs) chạy CLI riêng với `--scene --strict --critique`, chặn lỗi hình học và lỗi hoặc cảnh báo glTF. Xem thêm `qa.warnings` và `qa.lint` trong JSON từng món. Khi dựng lỗi xem `.asset-build-*/debug.log`. Chỉ công bố thư mục accessories sau khi cả bộ đạt kiểm tra.

## Dùng trong game

```js
// hero đã tạo bằng loadCharacter. bytes là ArrayBuffer GLB Marmor đã kiểm tra.
const wings = await hero.mount('back', bytes, {
  bone: 'Chest', offset: [0, .15, -.18], rotation: [Math.PI/2, 0, 0], scale: 1.6, clip: 'Glide'
})
// Trong vòng cập nhật, gọi một lần mỗi khung hình trước khi render.
hero.update(deltaSeconds, camera)
// Khi nhận sự kiện
wings?.play('Fold')
// Khi tháo
hero.unmount('back')
```

Các slot độc lập. Lệnh lắp bị thay thế hoặc bị hủy trả về null. Lắp thất bại giữ món cũ. Gọi `hero.dispose()` khi kết thúc. Đối tượng phụ kiện có `sockets`, `joints`, `clips` và `collisions`. Khối va chạm bị ẩn và cần được game đưa vào bộ vật lý. Với camera phối cảnh zoom 1, mức chi tiết chuyển ở 8 m, 16 m rồi tăng gấp đôi. Khi không truyền camera, giữ mức đang dùng.

Để xem một GLB Marmor riêng lẻ, dùng `loadAccessory(bytes)` từ [accessory.js](../three/accessory.js), thêm `scene` vào thế giới, chọn clip bằng `play`, gọi `update` rồi `dispose` khi bỏ. Dùng với tài sản tin cậy đã dựng. Các clip giữ rig gốc và không tự chuyển sang bộ xương người của Aster.
