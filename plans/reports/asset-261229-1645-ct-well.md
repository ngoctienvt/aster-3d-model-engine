# Thanh Luc | ct_well - kiem tra lai 29/12/2026

Da sua va kiem tra lai. Blender 5.2.2 LTS, Godot 4.8 stable mono Forward+ RTX 3060, iso 45 do.
Tham chieu: art-style-bible.md, assets.png o tren trai, qinglu-flat.png, characters.png. Khong suy dien mat sau tu anh truoc.
Truoc: ct-sample-baseline-iso.png (gieng, bep, kho mat song). Sau: ct_well-after.png va ct_well-after.png.json (gieng, bep; moi cap day du va cat mai).

## ENGINE
- props/kit.py: ong cu cao .28 + .22 lan do day, chi cham mat ngoai .5 o doan bang; tren doc con thap hon theo phap tuyen. Thay chi tiet chim bang luoi toa do tren nguon ql_tile, theo tile_cols va 7 hang moi doc.
- props/materials.py: bake men, ranh muc va mep ngang vao albedo, giam nang sang tren dinh. Khong doi API hay check.py. Mai khac giu duong dung cu.

## ASSET ct_well
- props/recipes/ct_well.py: 3 hang x 12 vien da sole tren loi vua toi thay slab chim; cot va con son go vuong, xa noc theo roof, xo lech ve truoc co quai va dai. Atlas 512 -> 1024, GLB 1.05 MB.
- props/out/ct_well/ct_well.glb (sinh lai, git ignored); bang chung: plans/reports/ct_well-after.png va plans/reports/ct_well-after.png.json. Bao cao nay thuoc asset.
- Luot 1: 1980 tam giac, 94 px UV chong o mieng/day xo. Luot 2: doi so canh xo va dai ve 8; UV, canh ho va mat rong deu 0. Nhat ky: props/out/ct_well/well-pass2.log.
- Body 1.48 x 1.40 m, 1x1 o 1.5 m; min_z va min_y = 0; mai doi xung rong 1.919 m, nho 0.210 m moi ben < 0.375 m. Godot nhan body va roof.

## Truoc -> sau (tam giac / outline thap nhat %)
- ct_well: 1856 / 97.18 -> 1888 / 98.48; issues: []
- ct_stove: 1607 / 98.21 -> 1607 / 98.37; issues: []
- frozen_pine_dead: 1548 / 97.47 -> 1548 / 97.52; issues: []

Dung lai voi tung ten tren: `blender -b --factory-startup --python-exit-code 1 -P props/forge.py -- NAME` roi `python props/check.py NAME`.
Godot: `Godot_v4.8-stable_mono_win64_console.exe --path godot --resolution 1280x960 --audio-driver Dummy --script res://tools/iso-proof.gd -- "D:/3D Model Engine/plans/reports/ct_well-after.png" "D:/3D Model Engine/props/out/ct_well/ct_well.glb" "D:/3D Model Engine/props/out/ct_stove/ct_stove.glb"`.
Nhan xet: doc duoc song va mach da o anh 320 px; mai con che mot phan xo, mep ngoai van la luoi tron, khong phai tung vien 3D. Chua thu mua/dem, zoom xa hay dung lai ct_store. Hoan tac rieng bang cach khoi phuc dung nhom nguon roi bake lai.
