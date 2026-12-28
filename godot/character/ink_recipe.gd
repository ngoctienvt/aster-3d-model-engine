extends RefCounted
## Loader and applier for modular ink-wash character recipes (recipes/ink/<id>.json).

const Slots = preload("res://character/slots.gd")

const SKIN_TONES := {
    "trang": Color("fce7dc"), "nga": Color("f8dcc9"), "am": Color("efc8af"),
    "mat-ong": Color("dfa985"), "ram-nang": Color("c58b66"),
    "tai": Color("e4dad6"), "xam-nhat": Color("cfc8c5"),
}
const BASE_SKIN := Color("f8dcc9")

const HAIR_COLORS := {
    "den-muc": [Color("110d11"), Color("251e24")],
    "nau-sam": [Color("33262a"), Color("5d4544")],
    "nau-do": [Color("3d1b15"), Color("6e3226")],
    "xam": [Color("494a50"), Color("787a82")],
    "bac": [Color("9c9ea6"), Color("d4d6dc")],
    "trang": [Color("c8cad0"), Color("eff0f4")],
    "do-huyet": [Color("4a1216"), Color("822228")],
    "xanh-reu": [Color("172922"), Color("315244")],
}

const HAIR_STREAKS := {
    "bac-thai-duong": {"region": "temples", "dark": Color("9c9ea6"), "light": Color("d8dae0")},
    "lon-do": {"region": "front_left", "dark": Color("6e1b20"), "light": Color("b03238")},
    "lon-bac": {"region": "front_left", "dark": Color("9c9ea6"), "light": Color("d8dae0")},
    "lon-trang": {"region": "front_left", "dark": Color("c8cad0"), "light": Color("f0f2f6")},
}

const CLOTH_PALETTES := {
    "muc-vang": {"light": Color("f3ebdd"), "dark": Color("2b292b"), "accent": Color("2f938c"), "gold": Color("d2a850")},
    "thanh-moc": {"light": Color("e4ece2"), "dark": Color("203a2d"), "accent": Color("5c9e72"), "gold": Color("d2a850")},
    "huyet-dang": {"light": Color("3c2528"), "dark": Color("1d1416"), "accent": Color("9c262b"), "gold": Color("b87e3c")},
    "dat-nau": {"light": Color("e4d6c0"), "dark": Color("4f3a29"), "accent": Color("8c5a32"), "gold": Color("b89558")},
    "trang-lam": {"light": Color("f2f4f8"), "dark": Color("2b4363"), "accent": Color("6fa3c7"), "gold": Color("c9b88a")},
    "tim-khoi": {"light": Color("e4dfe8"), "dark": Color("382c42"), "accent": Color("7a5991"), "gold": Color("c9a662")},
    "xam-tro": {"light": Color("cfd1d4"), "dark": Color("323438"), "accent": Color("646870"), "gold": Color("9c9a92")},
    "cam-dat": {"light": Color("efe0cc"), "dark": Color("7a4424"), "accent": Color("c77336"), "gold": Color("d4a64a")},
}

const BODY_PRESETS := {
    "nu-chuan": {"Height": 168., "Cranium": -.12, "Legs": 1., "Frame": -.6},
    "nu-manh": {"Height": 165., "Cranium": -.10, "Legs": .85, "Frame": -.85, "Waist": -.45, "Build": -.25},
    "nu-khoe": {"Height": 172., "Cranium": -.14, "Legs": .90, "Frame": -.15, "Build": .35, "Waist": .05},
    "nam-chuan": {"Height": 178., "Cranium": -.14, "Legs": .65, "Frame": .25, "Build": .45, "Waist": .30},
    "nam-cao-gay": {"Height": 185., "Cranium": -.18, "Legs": 1., "Frame": .05, "Build": -.05, "Waist": .05},
    "nam-luc-luong": {"Height": 184., "Cranium": -.16, "Legs": .45, "Frame": .80, "Build": .95, "Waist": .55},
    "map-lun": {"Height": 158., "Cranium": .05, "Legs": -.45, "Frame": .75, "Build": .55, "Waist": 1.},
    "gia-cong": {"Height": 162., "Cranium": -.08, "Legs": .10, "Frame": -.35, "Build": -.20, "Elder": 1.},
    "thieu-nien": {"Height": 150., "Cranium": .18, "Legs": .25, "Frame": -.55, "Build": -.35, "Junior": 0.},
}

const FACE_SHAPES := {
    "trai-xoan": {"Jaw": 0., "Cheeks": 0., "Chin": 0.},
    "v-line": {"Jaw": -.55, "Cheeks": -.25, "Chin": .45},
    "tron": {"Jaw": .35, "Cheeks": .65, "Chin": -.45},
    "vuong": {"Jaw": .85, "Cheeks": .25, "Chin": -.25},
    "dai": {"Jaw": -.15, "Cheeks": -.35, "Chin": .70},
    "goc-canh": {"Jaw": .65, "Cheeks": -.40, "Chin": .35},
    "hop-ma": {"Jaw": .20, "Cheeks": -.85, "Chin": .40},
    "bau": {"Jaw": .15, "Cheeks": .80, "Chin": -.60},
}

const NOSE_RELIEF := {
    "nho": {"Bridge": 0.}, "thang": {"Bridge": .35}, "cao-goc": {"Bridge": .75},
    "to-bet": {"Bridge": -.40}, "khoam": {"Bridge": .60}, "gay-lech": {"Bridge": .20},
}

const OUTFIT_SLOTS := {
    "kiem-khach": {"top": "ink-robe", "arms": "ink-sleeves", "shoulders": "ink-coat", "skirt": "ink-gown", "belt": "ink-sash", "boots": "ink-boots"},
    "dao-bao": {"top": "ink-top-dao-bao", "arms": "ink-arms-dao-bao", "shoulders": "", "skirt": "ink-skirt-dao-bao", "belt": "ink-belt-dao-bao", "boots": "ink-boots"},
    "tong-mon": {"top": "ink-top-tong-mon", "arms": "ink-arms-tong-mon", "shoulders": "", "skirt": "ink-skirt-tong-mon", "belt": "ink-belt-tong-mon", "boots": "ink-boots"},
    "vo-phuc": {"top": "ink-top-vo-phuc", "arms": "ink-arms-vo-phuc", "shoulders": "", "skirt": "ink-skirt-vo-phuc", "belt": "ink-belt-vo-phuc", "boots": "ink-boots"},
    "dan-lang": {"top": "ink-top-dan-lang", "arms": "ink-arms-dan-lang", "shoulders": "", "skirt": "ink-skirt-dan-lang", "belt": "ink-belt-dan-lang", "boots": "ink-boots"},
    "ca-sa": {"top": "ink-top-ca-sa", "arms": "ink-arms-ca-sa", "shoulders": "", "skirt": "ink-skirt-ca-sa", "belt": "", "boots": "ink-boots"},
    "ma-giao": {"top": "ink-top-ma-giao", "arms": "ink-arms-ma-giao", "shoulders": "", "skirt": "ink-skirt-ma-giao", "belt": "ink-belt-ma-giao", "boots": "ink-boots"},
    "suon-xam": {"top": "ink-top-suon-xam", "arms": "ink-arms-suon-xam", "shoulders": "", "skirt": "ink-skirt-suon-xam", "belt": "", "boots": "ink-boots"},
    "tho-san": {"top": "ink-top-tho-san", "arms": "ink-arms-vo-phuc", "shoulders": "", "skirt": "ink-skirt-tho-san", "belt": "ink-belt-vo-phuc", "boots": "ink-boots"},
    "sat-thu": {"top": "ink-top-sat-thu", "arms": "ink-arms-vo-phuc", "shoulders": "", "skirt": "ink-skirt-sat-thu", "belt": "ink-belt-vo-phuc", "boots": "ink-boots"},
    "thuong-nhan": {"top": "ink-top-thuong-nhan", "arms": "ink-arms-dao-bao", "shoulders": "", "skirt": "ink-skirt-dao-bao", "belt": "ink-belt-dao-bao", "boots": "ink-boots"},
    "duoc-su": {"top": "ink-top-duoc-su", "arms": "ink-arms-dan-lang", "shoulders": "", "skirt": "ink-skirt-dan-lang", "belt": "ink-belt-dan-lang", "boots": "ink-boots"},
    "giap-nhe": {"top": "ink-top-giap-nhe", "arms": "ink-arms-tong-mon", "shoulders": "", "skirt": "ink-skirt-tong-mon", "belt": "ink-belt-tong-mon", "boots": "ink-boots"},
    "quy-toc": {"top": "ink-top-quy-toc", "arms": "ink-arms-dao-bao", "shoulders": "", "skirt": "ink-skirt-dao-bao", "belt": "ink-belt-dao-bao", "boots": "ink-boots"},
}

const TIER_BUDGET := {
    "hero": {"ink-face": 11000, "ink-hair": 15000, "ink-cloth": 64000, "ink-prop": 5000, "other": 4500},
    "player": {"ink-face": 11000, "ink-hair": 15000, "ink-cloth": 64000, "ink-prop": 5000, "other": 4500},
    "npc": {"ink-face": 6500, "ink-hair": 8500, "ink-cloth": 16000, "ink-prop": 2500, "other": 1500},
    "villager": {"ink-face": 2400, "ink-hair": 3000, "ink-cloth": 5200, "ink-prop": 800, "other": 600},
    "enemy": {"ink-face": 2400, "ink-hair": 8000, "ink-cloth": 11000, "ink-prop": 800, "other": 600},
}

static func load_json(path: String) -> Dictionary:
    var full := path
    if not FileAccess.file_exists(full):
        full = ProjectSettings.globalize_path("res://../" + path)
    if not FileAccess.file_exists(full):
        push_error("Recipe file not found: " + path)
        return {}
    var text := FileAccess.get_file_as_string(full)
    var parsed = JSON.parse_string(text)
    if typeof(parsed) != TYPE_DICTIONARY:
        push_error("Invalid recipe JSON: " + full)
        return {}
    return parsed

static func skin_tint(recipe: Dictionary) -> Vector3:
    var key: String = recipe.get("face", {}).get("skin", "nga")
    var c: Color = SKIN_TONES.get(key, BASE_SKIN)
    return Vector3(c.r / BASE_SKIN.r, c.g / BASE_SKIN.g, c.b / BASE_SKIN.b)

static func proportions(recipe: Dictionary) -> Dictionary:
    var body: Dictionary = recipe.get("body", {})
    var preset_key: String = body.get("preset", "nu-chuan")
    if preset_key not in BODY_PRESETS:
        push_error("Unknown body preset: " + preset_key)
        return {}
    var out: Dictionary = BODY_PRESETS[preset_key].duplicate()
    var face: Dictionary = recipe.get("face", {})
    var shape_key: String = face.get("shape", "trai-xoan")
    if shape_key in FACE_SHAPES:
        for k in FACE_SHAPES[shape_key]:
            out[k] = FACE_SHAPES[shape_key][k]
    var nose_key: String = face.get("nose", "nho")
    if nose_key in NOSE_RELIEF:
        for k in NOSE_RELIEF[nose_key]:
            out[k] = NOSE_RELIEF[nose_key][k]
    for k in body:
        if k != "preset":
            out[k] = float(body[k])
    return out

static func outfit_spec(recipe: Dictionary, armed: bool) -> Dictionary:
    var out := {}
    for slot: String in Slots.OPTIONS:
        out[slot] = ""
    out["body"] = "body"
    out["head"] = "ink-head"

    var hair: Dictionary = recipe.get("hair", {})
    var back_id: String = hair.get("back", "duoi-ngua")
    out["hair"] = "ink-hair-" + back_id
    var fringe_id: String = hair.get("fringe", "re-ngoi")
    out["fringe"] = "" if fringe_id == "khong" else "ink-fringe-" + fringe_id

    var orn = hair.get("ornament", null)
    if orn != null and String(orn) != "":
        out["jewels"] = "ink-ribbon" if String(orn) == "day-buoc" else "ink-orn-" + String(orn)

    var robe_id: String = recipe.get("outfit", {}).get("robe", "kiem-khach")
    var map: Dictionary = OUTFIT_SLOTS.get(robe_id, {})
    if map.is_empty():
        push_error("Unknown outfit robe: " + robe_id)
        return {}
    for slot in map:
        out[slot] = map[slot]

    var beard = recipe.get("beard", null)
    if beard != null and String(beard) != "":
        out["facewear"] = "ink-beard-" + String(beard)
    for m in recipe.get("face", {}).get("marks", []):
        var mid: String = m if typeof(m) == TYPE_STRING else String(m.get("id", ""))
        if mid in ["bit-mat", "khan-che", "mat-na-go", "mat-na-ban", "non-la", "man-che"]:
            out["neck"] = "ink-mask-" + mid

    var props: Dictionary = recipe.get("props", {})
    var w = props.get("weapon", "")
    if armed and w != null and String(w) != "":
        out["weapon"] = String(w)
    var back_prop = props.get("back", "")
    if back_prop != null and String(back_prop) != "":
        out["back"] = String(back_prop)
    var extra: Array = props.get("extra", [])
    for e in extra:
        var eid := String(e)
        if eid in Slots.OPTIONS.pouch:
            out["pouch"] = eid
        elif eid in Slots.OPTIONS.offhand:
            out["offhand"] = eid
    return out

static func face_paths(recipe: Dictionary) -> Array[String]:
    var id: String = recipe.get("id", "")
    var base := ProjectSettings.globalize_path("res://../logs/faces/" + id)
    return [base + "-open.png", base + "-closed.png"]

static func apply(actor: Node3D, recipe: Dictionary, armed: bool = false) -> bool:
    var prop := proportions(recipe)
    if prop.is_empty():
        return false
    var spec := outfit_spec(recipe, armed)
    if spec.is_empty():
        return false
    for slot in spec:
        var piece: String = spec[slot]
        if piece != "" and piece not in Slots.OPTIONS.get(slot, []):
            push_error("Recipe part not registered in Slots.OPTIONS[" + slot + "]: " + piece)
            return false
    if not actor.fit(prop) or not actor.dress(spec):
        push_error("Failed to fit/dress recipe: " + String(recipe.get("id", "")))
        return false

    # Load per-character face textures from logs/faces/<id>-open/closed.png if present.
    var paths := face_paths(recipe)
    if "ink-face" in actor.materials:
        var fmat: ShaderMaterial = actor.materials["ink-face"]
        for i in 2:
            if FileAccess.file_exists(paths[i]):
                var img := Image.load_from_file(paths[i])
                if img != null:
                    img.convert(Image.FORMAT_RGBA8)
                    img.generate_mipmaps()
                    fmat.set_shader_parameter("face_open" if i == 0 else "face_closed", ImageTexture.create_from_image(img))
        fmat.set_shader_parameter("skin_tint", skin_tint(recipe))
    if "ink-skin" in actor.materials:
        actor.materials["ink-skin"].set_shader_parameter("skin_tint", skin_tint(recipe))
    if "ink-cloth" in actor.materials:
        var pid: String = recipe.get("outfit", {}).get("print", "truc")
        if pid in ["song", "hoa-mai", "day-leo", "hac", "la-cay"]:
            var ppath := ProjectSettings.globalize_path("res://../logs/prints/mountain-" + pid + ".png")
            if FileAccess.file_exists(ppath):
                var pimg := Image.load_from_file(ppath)
                if pimg != null:
                    pimg.convert(Image.FORMAT_RGB8)
                    pimg.generate_mipmaps()
                    actor.materials["ink-cloth"].set_shader_parameter("mountain", ImageTexture.create_from_image(pimg))
    return true

static func recolor_arrays(label: String, arrays: Array, recipe: Dictionary) -> Array:
    if recipe.is_empty():
        return arrays
    var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
    var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
    var out_c := colors.duplicate()

    if label == "ink-hair":
        var hkey: String = recipe.get("hair", {}).get("color", "nau-sam")
        var pair: Array = HAIR_COLORS.get(hkey, HAIR_COLORS["nau-sam"])
        var streak_key = recipe.get("hair", {}).get("streak", null)
        var streak: Dictionary = HAIR_STREAKS.get(String(streak_key), {}) if streak_key != null else {}
        if hkey != "nau-sam" or not streak.is_empty():
            for i in out_c.size():
                var c := out_c[i]
                var t := clampf((c.r - 0.18) / 0.22, 0., 1.)
                var d: Color = pair[0]
                var l: Color = pair[1]
                if not streak.is_empty():
                    var v := verts[i]
                    var hit := false
                    if streak.region == "temples" and absf(v.x) > 0.055 and v.z > -0.02 and v.y > 1.48 and v.y < 1.66:
                        hit = true
                    elif streak.region == "front_left" and v.x > 0.015 and v.x < 0.085 and v.z > 0.03:
                        hit = true
                    if hit:
                        d = streak.dark
                        l = streak.light
                out_c[i] = d.lerp(l, t)
        arrays[Mesh.ARRAY_COLOR] = out_c
    elif label == "ink-cloth":
        var pkey: String = recipe.get("outfit", {}).get("palette", "muc-vang")
        if pkey != "muc-vang" and pkey in CLOTH_PALETTES:
            var pal: Dictionary = CLOTH_PALETTES[pkey]
            for i in out_c.size():
                var c := out_c[i]
                var lum := 0.299 * c.r + 0.587 * c.g + 0.114 * c.b
                # Accent teal (ribbon/sash): green & blue noticeably above red.
                if c.g > c.r + 0.10 and c.b > c.r + 0.08:
                    var k := clampf(lum / 0.48, 0.45, 1.15)
                    out_c[i] = Color(pal.accent.r * k, pal.accent.g * k, pal.accent.b * k, c.a)
                # Gold trim: warm yellow-gold (r > g > b, r-b > 0.25).
                elif c.r > c.g and c.g > c.b + 0.10 and (c.r - c.b) > 0.25:
                    var k := clampf(lum / 0.65, 0.5, 1.15)
                    out_c[i] = Color(pal.gold.r * k, pal.gold.g * k, pal.gold.b * k, c.a)
                # Ivory / light fabric: high luminance, low saturation.
                elif lum > 0.62:
                    var k := clampf(lum / 0.90, 0.6, 1.08)
                    out_c[i] = Color(pal.light.r * k, pal.light.g * k, pal.light.b * k, c.a)
                # Dark ink / charcoal cloth: low luminance.
                elif lum < 0.35:
                    var k := clampf(lum / 0.18, 0.55, 1.4)
                    out_c[i] = Color(pal.dark.r * k, pal.dark.g * k, pal.dark.b * k, c.a)
                else:
                    # Midtone wash gradient: blend dark -> light by luminance.
                    var k := clampf((lum - 0.35) / 0.27, 0., 1.)
                    out_c[i] = pal.dark.lerp(pal.light, k)
            arrays[Mesh.ARRAY_COLOR] = out_c
        if recipe.get("outfit", {}).get("print", "truc") == "tron":
            var out_u := uvs.duplicate()
            for i in out_u.size():
                if out_u[i].x < 11.0:
                    out_u[i].x += 25.0
            arrays[Mesh.ARRAY_TEX_UV] = out_u
    return arrays
