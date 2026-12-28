extends RefCounted
# Conservative on-device cues for the drop zone and CLI. The full landmark fit
# is an offline authoring step. Never change the trained classifier's indices.
const LABELS={"head":["anime"],"hair":["anime-bob","anime-mist","anime-cascade"],"jewels":["tide-veil"]}

static func swatch(im: Image, origin: Vector2, scale: float, area: Rect2, iris:=false) -> Color:
    var start:=Vector2i(origin+scale*area.position)
    var stop:=Vector2i(origin+scale*area.end)
    var total:=Color(0.,0.,0.,0.)
    for y in range(maxi(0,start.y),mini(stop.y,im.get_height())):
        for x in range(maxi(0,start.x),mini(stop.x,im.get_width())):
            var c:=im.get_pixel(x,y)
            if c.a<.55 or c.v<.13 or (c.r>c.b and c.r>c.g and c.s<.32):
                continue
            var weight:=c.s*(1.-absf(c.v-.60)) if iris else .08+c.s*c.v
            if iris and c.v>.93:
                weight*=.23
            total+=c*weight
    if total.a<.3:
        return Color.TRANSPARENT
    return total/total.a

static func skin_box(im: Image) -> Rect2i:
    var w:=im.get_width()
    var h:=im.get_height()
    var mask:=PackedByteArray()
    mask.resize(w*h)
    for y in h:
        for x in w:
            var c:=im.get_pixel(x,y)
            if c.a>.7 and c.r>.59 and c.g>.37 and c.r>c.g+.045 and c.r>c.b+.015 and c.g>c.b*.78 and c.s<.57:
                mask[y*w+x]=1
    var largest:=0.
    var best:=Rect2i()
    for i in mask.size():
        if not mask[i]:
            continue
        var stack: Array[int]=[i]
        mask[i]=0
        var box:=Rect2i(i%w,i/w,1,1)
        var count:=0
        while not stack.is_empty():
            var p:=stack.pop_back() as int
            count+=1
            box=box.expand(Vector2i(p%w,p/w))
            for q in [p-1,p+1,p-w,p+w]:
                if q>=0 and q<mask.size() and mask[q] and absi(q%w-p%w)<=1:
                    mask[q]=0
                    stack.append(q)
        var aspect:=float(box.size.x)/box.size.y
        # Long sleeves and exposed thighs also form warm connected components.
        if aspect<.72 or aspect>1.82 or box.size.x<12 or box.get_center().y>.685*h:
            continue
        var center:=Vector2(box.get_center())/Vector2(w,h)
        var score:=count*maxf(.06,1.-3.8*absf(center.x-.5))*(1.-center.y)
        if score>largest:
            largest=score
            best=box
    return best

static func inspect(image: Image) -> Dictionary:
    var im:=image.duplicate() as Image
    var ratio:=minf(1.,384./maxi(im.get_width(),im.get_height()))
    im.resize(maxi(1,roundi(im.get_width()*ratio)),maxi(1,roundi(im.get_height()*ratio)),Image.INTERPOLATE_BILINEAR)
    var box:=skin_box(im)
    var width:=float(box.size.x)
    if width<12:
        return {}
    var fill:=width/im.get_height()
    var centered:=absf(float(box.get_center().x)/im.get_width()-.5)<.218
    var short_crop:=im.get_width()>im.get_height() and box.end.y>.5*im.get_height()
    var portrait:=centered and (fill>.238 or (short_crop and fill>.15))
    var origin:=Vector2(box.get_center().x,box.end.y-width*.665)
    var hair:=swatch(im,origin,width,Rect2(-.19,-.51,.38,.38))
    var left:=swatch(im,origin,width,Rect2(-.413,-.085,.19,.153),true)
    var right:=swatch(im,origin,width,Rect2(.223,-.085,.19,.153),true)
    var outer_l:=swatch(im,origin,width,Rect2(-.92,-.54,.28,.71))
    var outer_r:=swatch(im,origin,width,Rect2(.64,-.54,.28,.71))
    var hood:=outer_l.a>.5 and outer_r.a>.5 and absf(outer_l.v-outer_r.v)>.19 and absf(outer_l.s-outer_r.s)>.17
    var iris:=(left+right)*.5 if left.a*right.a>.1 else (left if left.a>0 else right)
    var anime:=portrait and hair.a>.5 and iris.a>.5 and (hair.s>.16 or iris.s>.21)
    var bottom:=swatch(im,origin,width,Rect2(-.99,1.2,.35,1.2))
    var long_hair:=bottom.a>.5 and absf(hair.h-bottom.h)<.07 and absf(hair.s-bottom.s)<.31
    return {"portrait":portrait,"anime":anime,"head_fill":snappedf(fill,.001),
        "frame":"portrait" if portrait else "body","face_box":[box.position.x,box.position.y,box.size.x,box.size.y],
        "source_size":[im.get_width(),im.get_height()],"hood":hood,
        "hair_id":"anime-mist" if hood else ("anime-cascade" if long_hair else "anime-bob"),
        "hair_color":hair.to_html(false),"iris_color":Color.from_hsv(iris.h,maxf(.29,iris.s),clampf(iris.v,.46,.83)).to_html(false)}

static func refine(cues: Dictionary,gear: Dictionary,colors: Dictionary,scores: Dictionary) -> void:
    if cues.get("portrait",false):
        for slot in ["weapon","offhand","back","pouch","train","tail","facewear"]:
            gear[slot]=""
            scores.erase(slot)
        cues.unseen=["hands","lower_body","back"]
    if not cues.get("anime",false):
        return
    gear.head="anime"
    gear.hair=cues.hair_id
    gear.jewels="tide-veil" if cues.hood else ""
    colors.hair=cues.hair_color
    colors.iris=cues.iris_color
    for slot in ["hair","jewels","skirt","boots","top","arms","belt","shoulders"]:
        scores.erase(slot)
    # These layers are proposed for coverage, never reported as observed.
    gear.shoulders=""
    gear.top="anime-coat"
    gear.arms="sleeves"
    gear.skirt="anime-flare"
    gear.belt=""
    gear.boots="riders"
    cues.proposed=["top","arms","skirt","boots"]
    cues.method="visible color regions"
