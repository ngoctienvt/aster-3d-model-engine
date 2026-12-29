extends RefCounted

static func carried(point: Vector3, piece: String, surface: int) -> bool:
    return piece == "ink-field-sleeves" or (piece == "body" and surface == 1 and point.y > .64 and absf(point.x) > .17 and point.y < 1.38)

static func fit(point: Vector3, piece: String, surface: int, male: bool) -> Vector3:
    var side := signf(point.x)
    var height := point.y
    if male:
        var shoulder := smoothstep(.93,1.32,height) * (1. - smoothstep(1.396,1.49,height))
        var torso := smoothstep(.99,1.18,height) * (1. - smoothstep(1.36,1.44,height))
        point.x *= 1. + .61 * shoulder + .15 * torso
        if carried(point,piece,surface) and side > 0.:
            var bend_arm := 1. - smoothstep(.72,1.16,height)
            point.z += .245 * bend_arm
            point.y += .226 * bend_arm
            point.x -= .164 * bend_arm
        if piece == "ink-robe" or absf(point.x) < .17:
            point.z *= 1. + .16 * torso
            point.z -= .035 * torso * smoothstep(.06,.135,point.z)
        else:
            var stance := 1. - smoothstep(.88,1.36,height)
            point.x += side * .096 * stance
            if piece in ["ink-arms-tong-mon", "ink-field-sleeves"]:
                var flare := 1. - smoothstep(.92,1.28,height)
                point.x += (point.x - side * .35) * .28 * flare
                point.z *= 1. + .38 * flare
                point.y -= .095 * flare * smoothstep(.32,.44,absf(point.x))
        return point
    if not carried(point,piece,surface):
        return point
    var left := side < 0.
    var bend := clampf((1.12-height)/.27,0.,1.)
    var upper := smoothstep(1.10,1.4,height)
    var elbow := Vector3(side*.30,.991,.104)
    var wrist := Vector3(-.317 if left else .122,.914 if left else 1.056,.318)
    var palm := Vector3(-.211 if left else .023,.918 if left else 1.129,.391 if left else .368)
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
