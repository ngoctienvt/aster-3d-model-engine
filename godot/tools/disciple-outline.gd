extends RefCounted

var trade_cut := ""
var palette: Dictionary
var front: Array
var side: Array
var rear: Array

func _init(sheet: Dictionary):
    palette = sheet.palette
    front = sheet.views[0].widths
    side = sheet.views[1].widths
    rear = sheet.views[2].widths

func fit(arrays: Array, piece: String, surface: int) -> void:
    var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
    var coords: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
    var shoulder := clampf((front[1]+rear[1])/.74,.92,1.13)
    var hair := piece.begins_with("ink-hair-") or piece.begins_with("ink-fringe-")
    var head := hair or piece == "ink-head"
    var coat := piece == "ink-robe" or piece == "ink-field-skirt" or piece.contains("sleeves") or piece.begins_with("ink-arms-")
    var cloth := Color(palette.cloth).srgb_to_linear()
    var locks := Color(palette.hair).srgb_to_linear()
    var skin := Color(palette.skin).srgb_to_linear()
    var male := palette.has("ridge")
    var trim := Color(palette.trim).srgb_to_linear()
    var belt := Color(palette.belt).srgb_to_linear()
    var knot := {}
    if piece == "ink-hair-bui-nho":
        var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
        for vertex in indices:
            if points[vertex].y > 1.752:
                knot[vertex] = true
        var previous := -1
        while previous != knot.size():
            previous = knot.size()
            for start in range(0,indices.size(),3):
                if knot.has(indices[start]) or knot.has(indices[start+1]) or knot.has(indices[start+2]):
                    for corner in 3:
                        knot[indices[start+corner]] = true
    if piece == "body" and surface == 1:
        var source: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
        var visible := PackedInt32Array()
        for start in range(0,source.size(),3):
            var highest := maxf(points[source[start]].y,maxf(points[source[start+1]].y,points[source[start+2]].y))
            if highest > .83 or (absf(points[source[start]].x) > .21 and highest > .64):
                visible.append_array(source.slice(start,start+3))
        arrays[Mesh.ARRAY_INDEX] = visible
    for index in points.size():
        var point := points[index]
        var shade := colors[index]
        if head:
            point.x *= clampf(front[0]/.31,.82,1.04)
            point.z *= clampf(side[0]/.335,.85,1.02)
            if male and piece == "ink-head":
                var chin := 1. - smoothstep(1.47,1.59,point.y)
                point.x *= 1.05 + .22 * chin
                point.y -= .012 * chin
            if hair and shade.r < .19 and shade.g < .12:
                shade = locks * (.86 + shade.r * 4.)
            if piece == "ink-head" and surface == 0 and shade.r > .4:
                shade = shade.lerp(skin,.48)
        if piece == "body" or piece == "ink-robe" or piece.contains("sleeves") or piece.begins_with("ink-arms-"):
            var torso := smoothstep(1.02,1.29,point.y)*(1.-smoothstep(1.35,1.48,point.y))
            point.x *= lerpf(1.,shoulder * (1.16 if male else 1.),torso)
            if male and piece == "ink-arms-vo-phuc":
                var flare := smoothstep(.98,1.095,point.y) * (1. - smoothstep(1.10,1.27,point.y)) if surface == 0 else 0.
                if surface == 0:
                    point.x += signf(point.x) * (.033 * torso + .046 * flare)
                point.z *= 1. + .48 * flare
                point.y += .035 * torso * smoothstep(.18,.31,absf(point.x))
            point.z *= lerpf(1.,clampf(side[1]/.236,.93,1.08),torso)
        if piece == "ink-field-skirt" and coords[index].x >= 22.9 and coords[index].x <= 24.1:
            var drop := 1.-smoothstep(.39,1.01,point.y)
            var width := lerpf(front[2],(front[3]+rear[3])*.5,drop)
            point.x *= lerpf(1.,clampf(width/.51,.86,1.13),drop)
            point.z *= lerpf(1.,clampf(side[3]/.41,.86,1.1),drop)
            if palette.has("ridge") and point.y < .54 + .056*sin(point.x*24.+point.z*8.) and shade.r > .4:
                shade = Color(palette.ridge).srgb_to_linear()
        if coat and shade.r > .46 and shade.b > .26:
            shade = cloth * clampf(shade.r/.85,.86,1.12)
        if male:
            if piece == "ink-field-skirt" and coords[index].x >= 22.9 and coords[index].x <= 24.1:
                var drop := 1. - smoothstep(.45,1.,point.y)
                point.x = (point.x - .042 * drop) * (1. - .19 * drop)
                point.z *= 1. - .15 * drop
                point.y -= .079 * drop * smoothstep(.065,.21,absf(point.x))
                var peak := .515 + .125 * absf(sin(13. * point.x + 4. * point.z))
                if point.y < peak:
                    shade = Color(palette.ridge).srgb_to_linear() if point.y > peak - .072 else Color(palette.gold).srgb_to_linear()
                if point.y < .415:
                    shade = trim
            if piece.begins_with("ink-belt-") and surface == 0:
                shade = belt
                point.y = 1.055 + (point.y - 1.055) * (1.2 + .35 * smoothstep(.91,1.01,point.y))
                point.x *= 1.06
                point.z *= 1.09
            if piece == "ink-robe" and point.z > .045 and absf(point.x - (point.y - 1.24) * .55) < .042:
                shade = trim
            if piece == "ink-arms-vo-phuc" and (point.y > 1.31 or point.y < 1.09):
                shade = trim
            if piece == "ink-scabbard" and (surface != 0 or point.z < .08 or point.x > .19):
                if surface == 0:
                    shade = Color(palette.gold).srgb_to_linear() if shade.r > .12 or point.y < .59 else Color(palette.pants).srgb_to_linear() * .48
        if knot.has(index):
            point.x *= 1.48
            point.y = (1.777 if male else 1.564) + (point.y - 1.775) * 1.33
            point.z = (-.055 if male else -.165) + (point.z + .052) * 1.38
        elif hair and point.y > 1.713:
            point.y -= .035*smoothstep(1.713,1.79,point.y)
        if piece == "ink-field-ties":
            var fall := clampf((1.744 - point.y) / .33,0.,1.)
            var strand := signf(point.x)
            point.x = (.035 if male else -.09) - absf(point.x) * (1.92 if male else 1.05) + strand * (.03 + .045 * fall)
            point.y -= (.015 if male else .157) + strand * .052 * fall
            point.z = -.108 - .105 * fall + point.z * .22
            shade = trim
        if not male and piece == "ink-field-basket" and surface == 0:
            var roundness := .79 + .15 * cos(clampf((point.y - .97) * 11.,-1.8,1.8))
            point.x = -.347 + (point.x + .19) * roundness
            point.z = .305 + (point.z - .19) * roundness
            point.y = 1.075 + (point.y - 1.015) * .92
        if not male and piece in ["ink-field-sleeves", "body"] and point.x < -.15 and point.y < 1.25 and point.z > .07:
            point.z -= .109 * smoothstep(.07,.29,point.z)
            point.x -= .049 * smoothstep(.07,.26,point.z)
        if piece == "ink-field-sleeves" and point.y < 1.12 and shade.r < .36:
            shade = trim
        if piece == "ink-field-basket" and surface == 0 and shade.r > shade.g and point.y < 1.11:
            shade = Color(palette.basket).srgb_to_linear()*clampf(shade.r*2.,.54,1.4)
        points[index] = point
        colors[index] = shade
    arrays[Mesh.ARRAY_VERTEX] = points
    arrays[Mesh.ARRAY_COLOR] = colors

func fit_trade(arrays: Array, piece: String, surface: int) -> void:
    var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
    var robe := piece.begins_with("ink-skirt-")
    var sleeve := piece.begins_with("ink-arms-")
    if not (robe or sleeve or piece.begins_with("ink-top-") or piece.begins_with("ink-belt-")):
        return
    var cloth := Color(palette.cloth).srgb_to_linear()
    var trim := Color(palette.trim).srgb_to_linear()
    var artisan := trade_cut in ["smith","carpenter"]
    var smith := trade_cut == "smith"
    for index in points.size():
        var point := points[index]
        var fall := 1. - smoothstep(.4,1.,point.y)
        var shade := colors[index]
        if robe:
            point.x *= lerpf(1.,clampf((front[3]+rear[3])/.95,.93,1.18),fall)
            point.z *= lerpf(1.,clampf(side[3]/.36,.98,1.16),fall)
            if artisan:
                var puff := smoothstep(.26,.48,point.y) * (1. - smoothstep(.59,.89,point.y))
                point.x = points[index].x * (1.04 + .21 * puff)
                point.z = points[index].z * (1.1 + .38 * puff)
            else:
                point.y -= (.09 if trade_cut == "scholar" else .046) * fall
        if sleeve:
            point.x *= lerpf(1.,clampf(front[1]/.45,.98,1.09),smoothstep(.95,1.34,point.y))
        if piece.begins_with("ink-belt-") and surface == 0:
            shade = Color(.012,.18,.17)
        elif (robe and (point.y < .32 or (point.z > .09 and absf(point.x) < .047))) or (sleeve and point.y < .99):
            shade = trim
        elif piece.begins_with("ink-top-") and point.z > .06 and point.y < 1.24 and front[1] > .4:
            shade = trim
        elif shade.r > .25:
            shade = cloth * clampf(shade.r * 1.32,.67,1.08)
        if robe or sleeve:
            arrays[Mesh.ARRAY_TEX_UV][index].x += 40.
        if artisan and not robe:
            point.x *= (1.17 if smith else 1.13) + (.24 if smith else .21) * smoothstep(1.04,1.37,point.y)
            point.z *= 1.17
        if robe:
            shade = trim if point.y < .21 else cloth
            if artisan:
                shade = Color(palette.pants if point.y > .36 else palette.belt).srgb_to_linear()
            if not artisan and point.z > .04 and absf(absf(point.x)-.105) < .028:
                shade = trim
        elif sleeve and artisan:
            shade = Color(palette.skin).srgb_to_linear() if smith or point.y < 1.08 else cloth
            if smith and point.y < 1.04:
                shade = Color(palette.hair).srgb_to_linear() if point.y < 1. else Color(palette.accent).srgb_to_linear()
        elif sleeve:
            shade = trim if point.y < .91 else cloth
            point.z *= .72
        elif piece.begins_with("ink-top-"):
            shade = cloth
        elif piece.begins_with("ink-belt-"):
            shade = Color(.012,.18,.17) if surface == 0 else Color(palette.accent).srgb_to_linear()
        points[index] = point
        colors[index] = shade
    arrays[Mesh.ARRAY_VERTEX] = points
    arrays[Mesh.ARRAY_COLOR] = colors
