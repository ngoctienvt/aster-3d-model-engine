extends RefCounted
# Fixed-size visual descriptor shared between training frames and dropped images.
const Reference = preload("res://agent/reference.gd")
const WIDTH := 72
const HEIGHT := 144
const COLS := 9
const ROWS := 18

static func valid_image(path: String) -> bool:
    if not path.is_absolute_path() or path.begins_with("//") or path.begins_with("\\\\"):
        return false
    if path.get_extension().to_lower() not in ["png","jpeg","jpg","webp"]:
        return false
    var file := FileAccess.open(path,FileAccess.READ)
    if file == null or file.get_length()>20*1024*1024 or file.get_length()<32:
        return false
    file.big_endian = true
    var type := file.get_32()
    var w := 0
    var h := 0
    if type==0x89504e47:
        file.seek(16)
        w = file.get_32()
        h = file.get_32()
    elif type>>16==0xffd8:
        file.seek(2)
        while file.get_position()+8<file.get_length() and file.get_position()<1048576:
            if file.get_8()!=255:
                return false
            var marker := file.get_8()
            var size := file.get_16()
            if marker in [192,193,194]:
                file.get_8()
                h = file.get_16()
                w = file.get_16()
                break
            if size<2:
                return false
            file.seek(file.get_position()+size-2)
    elif type==0x52494646:
        file.seek(8)
        if file.get_32()!=0x57454250:
            return false
        var chunk := file.get_32()
        file.big_endian = false
        if chunk==0x56503858:
            file.seek(24)
            w = (file.get_32()&0xffffff)+1
            file.seek(27)
            h = (file.get_32()&0xffffff)+1
        elif chunk==0x56503820:
            file.seek(26)
            w = file.get_16()&0x3fff
            h = file.get_16()&0x3fff
        elif chunk==0x5650384c:
            file.seek(21)
            var info := file.get_32()
            w = (info&0x3fff)+1
            h = ((info>>14)&0x3fff)+1
    return w>=16 and h>=16 and w<=8192 and h<=8192 and w*h<=20000000

static func load_image(path: String) -> Image:
    if not valid_image(path):
        return null
    var img := Image.load_from_file(path)
    if img==null or img.is_empty():
        return null
    return img

static func background(img: Image) -> Color:
    var corners := []
    for x in [0,img.get_width()-1]:
        for y in [0,img.get_height()-1]:
            corners.append(img.get_pixel(x,y))
    return (corners[0]+corners[1]+corners[2]+corners[3])*.25

static func subject(c: Color, bg: Color) -> bool:
    if c.a<.4:
        return false
    return bg.a<.4 or maxf(absf(c.r-bg.r),maxf(absf(c.g-bg.g),absf(c.b-bg.b)))>.089

static func crop(img: Image, bg: Color) -> Image:
    var ratio := minf(1.,320./maxi(img.get_width(),img.get_height()))
    if ratio<1.:
        img.resize(maxi(1,roundi(img.get_width()*ratio)),maxi(1,roundi(img.get_height()*ratio)),Image.INTERPOLATE_BILINEAR)
    var ext := Rect2i()
    var columns := PackedInt32Array()
    columns.resize(img.get_width())
    var seen := 0
    for y in img.get_height():
        for x in img.get_width():
            if subject(img.get_pixel(x,y),bg):
                var pt := Vector2i(x,y)
                if not seen:
                    ext = Rect2i(pt,Vector2i.ONE)
                ext = ext.expand(pt)
                seen += 1
                columns[x] += 1
    if seen<35 or ext.size.x<6 or ext.size.y<10:
        return null
    # Long weapons make the bounding box asymmetric. Centre on the strongest vertical
    # run through the torso, then retain the original aspect and the space around it.
    var half := maxi(2,roundi(ext.size.y*.057))
    var mass := 0
    var best := 0
    var center := ext.get_center().x
    for x in columns.size()+half:
        if x<columns.size():
            mass += columns[x]
        if x>2*half:
            mass -= columns[x-2*half-1]
        if mass>best:
            best=mass
            center=x-half
    var width := roundi(ext.size.y*1.5)
    var box := Rect2i(center-(width>>1),ext.position.y,width,ext.size.y)
    var full := Image.create(width,box.size.y,false,img.get_format())
    full.fill(bg)
    var src := box.intersection(Rect2i(Vector2i.ZERO,img.get_size()))
    full.blit_rect(img,src,src.position-box.position)
    full.resize(3*WIDTH,HEIGHT,Image.INTERPOLATE_BILINEAR)
    return full

static func skin(c: Color) -> bool:
    return c.r>.65 and c.r-c.b>.075 and c.g>.43 and c.g>.90*c.b and c.h<.113 and c.s<.53

static func features(img: Image) -> Dictionary:
    var use_matte := Reference.varied(img)
    var folded := false
    if use_matte:
        var k := minf(1.,320./maxi(img.get_width(),img.get_height()))
        img.resize(maxi(4,roundi(img.get_width()*k)),maxi(4,roundi(img.get_height()*k)),Image.INTERPOLATE_BILINEAR)
        folded=preload("res://agent/folds.gd").fan(img)
        img = Reference.matte(img)
    var bg := background(img)
    var full := crop(img,bg)
    if full==null:
        return {}
    var cut := full.get_region(Rect2i(WIDTH,0,WIDTH,HEIGHT))
    var data := PackedFloat32Array()
    var offset := COLS*ROWS*4
    data.resize(offset+COLS*3*ROWS*2)
    for y in HEIGHT:
        for x in 3*WIDTH:
            var pixel := full.get_pixel(x,y)
            if not subject(pixel,bg):
                continue
            var cell := offset+((y>>3)*COLS*3+(x>>3))*2
            data[cell] += 1./64.
            data[cell+1] += pixel.get_luminance()/64.
    var hair := Color(0.,0.,0.,0.)
    var votes := PackedFloat32Array()
    votes.resize(16)
    var hues := []
    for i in votes.size():
        hues.append(Color(0.,0.,0.,0.))
    for y in HEIGHT:
        for x in WIDTH:
            var c := cut.get_pixel(x,y)
            if not subject(c,bg):
                continue
            var is_skin := skin(c)
            var i := ((y>>3)*COLS+(x>>3))*4
            data[i]+=1./64
            data[i+1]+=c.get_luminance()/64.
            data[i+2]+=c.s/64.
            data[i+3]+=(1./64 if is_skin else 0.)
            if y>1 and y<11 and x>=20 and x<=52 and not is_skin:
                hair += c
            if y>25 and y<88 and not is_skin and c.s>.18 and c.v>.19:
                var k := roundi(c.h*16)%16
                var weight := c.s*c.s*c.v*c.v
                votes[k]+=weight
                hues[k]+=c*weight
    var palette := {}
    if hair.a>4:
        palette.hair = (hair/hair.a).to_html(false)
    var idx := -1
    var best := 4.
    for j in votes.size():
        if votes[j]>best:
            best = votes[j]
            idx = j
    if idx>=0:
        var winner: Color = hues[idx]/best
        palette.fabric = Color.from_hsv(winner.h,winner.s,clampf(winner.v,.38,.83)).to_html(false)
    var result := {"features":data, "dyes":palette}
    if use_matte:
        var reference := Reference.swatches(cut)
        reference.folding_fan = folded
        result.reference = reference
        result.dyes = reference.dyes
    return result
