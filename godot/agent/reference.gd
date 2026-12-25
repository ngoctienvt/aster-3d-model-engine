extends RefCounted
# Non-uniform photography needs a different matte from the single colour renders.
static func matte(src: Image) -> Image:
    return preload("res://agent/matte.gd").extract(src)

static func varied(img: Image) -> bool:
    var ref := img.get_pixel(0,0)
    if ref.a<.45:
        return false
    for i in [0,1,2,3,4]:
        for x in [0,img.get_width()-1]:
            var test := img.get_pixel(x,(img.get_height()-1)*i>>2)
            if absf(ref.r-test.r)+absf(ref.g-test.g)+absf(ref.b-test.b)>.185:
                return true
    return false

static func swatches(cut: Image) -> Dictionary:
    var hairs := []
    var votes := PackedFloat32Array()
    votes.resize(24)
    var hues := []
    for i in votes.size():
        hues.append(Color(0.,0.,0.,0.))
    var hair_ends := 0
    var crown_area := 0
    var wing := 0
    var n := 0
    var skirt_fill := 0
    var skin_below_waist := 0
    for y in 144:
        for x in 72:
            var c := cut.get_pixel(x,y)
            if c.a<.6:
                continue
            n+=1
            if y>=5 and y<28:
                crown_area+=1
            var warm := (c.h<.124 or c.h>.964) and c.r>.54 and c.g>.27 and c.s<.56
            if y>=5 and y<29 and x>=17 and x<=55 and not warm:
                hairs.append(c)
            if y>=88 and y<119 and abs(x-36)<18:
                if warm:
                    skin_below_waist += 1
                else:
                    skirt_fill += 1
            if y>42 and y<84 and abs(x-36)>17 and c.v<.23:
                hair_ends+=1
            if y>=54 and y<=79 and abs(x-36)>20:
                wing+=1
            if y<47 or y>122 or warm or c.s<.175 or c.v<.156:
                continue
            var k := roundi(c.h*24)%24
            var weight := .42+minf(.46,c.s)*.97
            # Ignore specular gold fittings and skin in the garment vote.
            if c.h>.04 and c.h<.138:
                weight *= .34
            votes[k]+=weight
            hues[k]+=c*weight
    var palette := {}
    if hairs.size()>28:
        hairs.sort_custom(func(a: Color,b: Color): return a.v<b.v)
        var total := Color(0,0,0,0)
        for i in range(int(hairs.size()*.19),int(hairs.size()*.54)):
            total += hairs[i]
        var hair := total/total.a
        palette.hair = hair.to_html(false)
    var best := 0.
    for k in 24:
        var prev := posmod(k-1,24)
        var next := (k+1)%24
        var score := votes[k]+.67*(votes[next]+votes[prev])
        if score>best and score>10.:
            best = score
            var totals: Color = hues[k]+.67*(hues[prev]+hues[next])
            var chosen: Color = totals/score
            palette.fabric = Color.from_hsv(chosen.h,clampf(chosen.s*1.27,.3,.96),clampf(chosen.v*1.37,.32,.89)).to_html(false)
    var full_length := float(skirt_fill-skin_below_waist)/(31.*35.) > .79
    return {"dyes":palette,"long_hair":hair_ends>30,"full_length":full_length,
        "head_fill":float(crown_area)/(23.*72.),"volume":float(wing)/780.,"coverage":float(n)/10368.}
