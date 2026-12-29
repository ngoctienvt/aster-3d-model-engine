extends RefCounted

static func carried(point: Vector3, piece: String, surface: int) -> bool:
    return piece in ["ink-field-sleeves", "ink-arms-vo-phuc"] or (piece == "body" and surface == 1 and point.y > .64 and absf(point.x) > .17 and point.y < 1.38)

static func fit(point: Vector3, piece: String, surface: int, male: bool) -> Vector3:
    var side := signf(point.x)
    var height := point.y
    if piece == "body" and surface == 1 and height > 1.16:
        var hidden := smoothstep(1.16,1.27,height) * (1. - smoothstep(1.37,1.435,height))
        var outer := smoothstep(.045,.14,absf(point.x))
        point.x *= 1. - .34 * hidden
        point.z *= 1. - .46 * hidden
        point.y -= .075 * outer * smoothstep(1.21,1.32,height)
        if male:
            var neck := smoothstep(1.36,1.43,height)
            point.x *= 1. + .29 * neck
            point.z *= 1. + .15 * neck
        return point
    if male:
        var shoulder := smoothstep(.93,1.32,height) * (1. - smoothstep(1.396,1.49,height))
        var torso := smoothstep(.99,1.18,height) * (1. - smoothstep(1.36,1.44,height))
        if carried(point,piece,surface):
            var bend := 1. - smoothstep(.77,1.17,height)
            var sleeve := piece != "body"
            var taper := smoothstep(.94,1.26,height)
            var axis := .22 + (1.11-height)*.166
            var lateral := absf(point.x) - axis
            if sleeve:
                lateral *= lerpf(.88,1.48,taper)
                point.z *= lerpf(.91,1.38,taper)
                point.y += .038*taper - .016*(1.-taper)
            point.x = side * (axis + lateral + .078*shoulder + .012 - .075*bend)
            point.z += (.205 if side > 0. else .07)*bend
            point.y += (.19 if side > 0. else .035)*bend
        else:
            point.x *= 1. + .47 * shoulder + .14 * torso
            point.z *= 1. + .19 * torso
            if piece == "body" and height > 1.39:
                point.x *= 1.22
                point.z *= 1.19
        return point
    if not carried(point,piece,surface):
        return point
    var left := side < 0.
    var bend := clampf((1.12-height)/.27,0.,1.)
    var upper := smoothstep(1.10,1.4,height)
    var elbow := Vector3(side*.30,.991,.104)
    var wrist := Vector3(-.355 if left else .246,.927 if left else 1.108,.267)
    var palm := Vector3(-.24 if left else .222,.958 if left else 1.19,.376 if left else .201)
    var center := elbow.lerp(wrist,bend).lerp(Vector3(side*.17,1.40,0.),upper)
    center = center.lerp(palm,clampf((.86-height)/.155,0.,1.))
    var lateral := point.x - side * (.22 + (1.11-height)*.166)
    var depth := point.z - lerpf(-.014,.024,bend)
    var angle := smoothstep(.84,1.19,height)*1.48
    if piece == "body":
        var grip := 1. - smoothstep(.80,.94,height)
        center.y -= .012 * grip
        center.z += .012 * grip
        return center + Vector3(lateral, depth * (1. + .24 * grip), lateral * (-side) * grip + depth * upper)
    var breadth := 1. + .27 * (1. - upper)
    return center + Vector3(lateral*breadth,depth*cos(angle)*breadth,depth*sin(angle)*breadth)
