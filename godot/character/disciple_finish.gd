extends RefCounted

const JOBS := ["disciple_swordsman", "disciple_herbalist", "disciple_smith", "disciple_carpenter", "disciple_healer", "disciple_scholar"]

static func tailor(arrays: Array, piece: String, surface: int, job: String, palette: Dictionary) -> void:
    var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
    var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
    var sword := job == "disciple_swordsman"
    var herbal := job == "disciple_herbalist"
    var artisan := job in ["disciple_smith", "disciple_carpenter"]
    var top := piece == "ink-robe" or piece.begins_with("ink-top-")
    var sleeve := piece.contains("sleeves") or piece.begins_with("ink-arms-")
    var trim := Color(palette.trim).srgb_to_linear()
    for index in points.size():
        var point := points[index]
        var shade := colors[index]
        var normal := normals[index]
        if top and point.z > .046 and point.y > 1.11 and point.y < 1.445:
            var rise := point.y - 1.236
            var seam := absf(point.x - rise * .69)
            if rise > 0.:
                seam = minf(seam, absf(point.x + rise * .69))
            shade = shade.lerp(trim * .72, 1. - smoothstep(.021, .039, seam))
        if sleeve or top:
            var shoulder := smoothstep(1.14,1.33,point.y) * (1. - smoothstep(1.36,1.47,point.y))
            if sword:
                point.x *= 1. + .085 * shoulder
            if sleeve and surface == 0:
                var cuff := smoothstep(.73,.95,point.y) * (1. - smoothstep(1.02,1.23,point.y))
                if artisan:
                    var muscle := sin(PI * clampf((point.y - 1.04) / .39,0.,1.))
                    point += Vector3(normal.x,0.,normal.z) * muscle * .013
                else:
                    point.z *= 1. + .19 * cuff
                    point.y -= .042 * cuff * smoothstep(.18,.42,absf(point.x))
                    point.x *= 1. + .063 * cuff
            shade *= .96 + .13 * smoothstep(.32,.95,absf(normal.x)) + .035 * normal.y
        if sword and piece == "ink-head" and surface == 0:
            point.x *= 1. - .095 * (1. - smoothstep(1.46,1.56,point.y))
        if sword and piece == "ink-hair-bui-nho" and point.y > 1.735:
            point.y += .028 * smoothstep(1.735,1.8,point.y)
        if herbal and piece == "ink-field-basket" and surface == 0:
            point += Vector3(.084,-.046,-.062)
            if point.y > 1.11 and shade.g > shade.r:
                shade = shade.lerp(Color("4f9955").srgb_to_linear(),.56)
        if herbal and piece == "body" and absf(point.x) > .18 and point.y > .72 and point.y < 1.06:
            shade = shade.lerp(Color(palette.skin).srgb_to_linear(),.66)
        if herbal and sleeve and point.y < 1.11:
            shade = Color("539c78").srgb_to_linear() * (.95 + .1 * normal.y)
        colors[index] = shade
        points[index] = point
    arrays[Mesh.ARRAY_VERTEX] = points
    arrays[Mesh.ARRAY_COLOR] = colors
