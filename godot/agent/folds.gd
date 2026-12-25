extends RefCounted
# A folding fan has repeated light and dark ribs radiating from the handle.
# Seek the same ridges on two concentric arcs, and check for a distinct outer rim.
const RAYS := 64

static func fan(img: Image) -> bool:
    var w := img.get_width()
    var h := img.get_height()
    if h<96 or w<64:
        return false
    var paper := PackedFloat32Array()
    paper.resize(w*h)
    var count := 0
    for y in h:
        for x in w:
            var c := img.get_pixel(x,y)
            if c.a>.65 and c.r>.58 and c.g>.46 and c.b>.27 and c.r>c.g and c.g>c.b and c.s<.55:
                paper[y*w+x]=c.get_luminance()
                count+=1
    if count<h*h*.004:
        return false
    for ratio in [.075,.09,.105,.125,.15,.18,.21]:
        var radius := roundi(h*float(ratio))
        var step_by := maxi(2,roundi(radius*.078))
        var far := ceili(1.13*radius)
        var lookup := PackedInt32Array()
        for i in RAYS+18:
            var d := Vector2.from_angle(TAU*i/RAYS)
            for t in [.68,.87,1.13]:
                lookup.append(roundi(d.x*radius*t)+w*roundi(d.y*radius*t))
        for y in range(maxi(far,int(h*.29)),mini(h-far,int(h*.85)),step_by):
            for x in range(far,w-far,step_by):
                var pivot := y*w+x
                var run:=0
                var changes:=0
                var rim:=0
                var prev:=0.
                var sign_prev:=0.
                for i in range(0,lookup.size(),3):
                    var first := paper[pivot+lookup[i]]
                    var last := paper[pivot+lookup[i+1]]
                    if first==0. or last==0. or absf(first-last)>.146:
                        run=0
                        changes=0
                        rim=0
                        prev=0.
                        sign_prev=0.
                        continue
                    run+=1
                    if absf(last-paper[pivot+lookup[i+2]])>.125:
                        rim+=1
                    var brightness: float = (first+last)*.5
                    var diff:=brightness-prev
                    if absf(diff)>.017:
                        if sign_prev*diff<0.:
                            changes+=1
                        sign_prev=signf(diff)
                    prev=brightness
                    if run>=15 and changes>=8 and rim>=run*.65:
                        return true
    return false
