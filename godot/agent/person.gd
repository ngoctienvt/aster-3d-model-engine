extends RefCounted
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
const FACES := {"anime":"anime","lyra":"head","dahlia":"dahlia","mei":"mei","rhea":"rhea","kestrel":"kestrel",
    "soren":"soren","piper":"piper","orion":"orion","iris":"iris"}
const BUILDS := {
    "lean":{"Frame":-.66,"Build":-.16,"Waist":-.49},
    "average":{"Frame":0.,"Build":0.,"Waist":0.},
    "strong":{"Frame":.64,"Build":.89,"Waist":-.1},
    "broad":{"Frame":.89,"Build":.36,"Waist":.92}
}

static func word(text: String, options: Array) -> bool:
    for option in options:
        if text.contains(" "+option+" "):
            return true
    return false

# Units have precedence over bare numbers so that "8 tuổi, cao 1m25" stays unambiguous.
static func centimetres(source: String) -> float:
    var text := source.to_lower().replace("mét","m").replace("metres","m").replace("meters","m")
    var patterns := [
        r"(?<![\d.])(-?\d{1,4}(?:[.,]\d+)?)\s*(?:cm|centimeters?|centimetres?)\b",
        r"(?<!\d)(-?\d)\s*m\s*(\d{1,2})\b",
        r"(?<!\d)(-?\d+(?:[.,]\d+)?)\s*m\b",
        r"\b(?:cao|height|tall)\s*[:=]?\s*(-?\d{2,4}(?:[.,]\d+)?)\b"]
    for i in patterns.size():
        var hit := RegEx.create_from_string(patterns[i]).search(text)
        if hit:
            var number := hit.get_string(1).replace(",",".").to_float()
            if i==1:
                number += float("0."+hit.get_string(2))
            if i in [1,2]:
                number *= 100.
            return snappedf(number,.1) if number>=Stature.MIN_CM and number<=Stature.MAX_CM else -1.
    return 0.

static func group(text: String) -> String:
    var years := RegEx.create_from_string(r"\b(\d{1,3})\s*(?:tuoi|years? old|yrs? old|yo)\b").search(text)
    if years:
        var age := years.get_string(1).to_int()
        return "child" if age<18 else ("elder" if age>=60 else "adult")
    if word(text,["tre em","tre con","con nit","em be","baby","so sinh","nho tuoi","be gai","be trai","thieu nhi","nhi dong","dua tre",
            "cau be","co be","kid","child","little girl","little boy","boy","schoolgirl","schoolboy"]):
        return "child"
    if text.begins_with(" be ") or text.contains(" cho be "):
        return "child"
    if word(text,["nguoi gia","cao tuoi","lon tuoi","lao","ong gia","ba gia","ong cu","ba cu","cu gia",
            "gia","elder","elderly","old man","old woman","grandmother","grandfather","senior","aged"]):
        return "elder"
    if word(text,["nguoi lon","truong thanh","adult"]):
        return "adult"
    return ""

static func preset(text: String) -> String:
    if word(text,["soi","wolf","fen","werewolf","wolfkin"]):
        return "wolf"
    if word(text,["hoc viec","page","hoc tro"]) or group(text)=="child":
        return "page"
    if word(text,["binh minh","hong ngoc","ky binh","dawn","vay do","vay hong","ao do","red dress","jabot"]):
        return "dawn"
    if word(text,["lop lot","do tap","base","bodysuit"]):
        return "base"
    if word(text,["ngoc lan","co trang","giao linh","hanfu","kimono","trung hoa","jade","vay dai","tay loe"]):
        return "jade"
    if word(text,["chien binh","ve binh","ky si","kiem si","hiep si","knight","warden","warrior","dai kiem","giap tam","giap bac"]):
        return "warden"
    if word(text,["xa thu","cung thu","kiem lam","tho san","ranger","archer","hunter"]):
        return "ranger"
    if word(text,["hien gia","hien scholar","sage"]) or (group(text)=="elder" and masculine(text)):
        return "sage"
    if word(text,["phap su","phu thuy","mage","wizard","sorcerer","magus"]) or group(text)=="elder":
        return "magus"
    if masculine(text) or word(text,["trinh sat","scout","dao tac","rogue","sat thu"]):
        return "scout"
    return "tide"

static func masculine(text: String) -> bool:
    return word(text,["nam","dan ong","anh chang","trai","ong","male","man","boy","grandfather","kestrel","soren","orion"])

static func interpret(text: String, raw: String, key: String, gear: Dictionary, dyes: Dictionary) -> Dictionary:
    var shape := Slots.profile(key)
    var stage := group(text)
    var male := masculine(text)
    var female := word(text,["nu","phu nu","co gai","gai","ba","female","woman","girl","grandmother"])
    if stage=="" and key=="magus" and not word(text,["magus"]):
        stage="adult"
    if stage!="":
        var sizes := {"child":127.,"elder":165. if male else 158.,"adult":178. if male else 170.}
        shape.erase("Junior")
        shape.erase("Elder")
        if stage!=Stature.age(Slots.profile(key)) or not "Height" in shape:
            shape.Height = sizes[stage]
        if stage=="child":
            shape.Junior = 1.
            gear.head = "piper"
            gear.hair = "crop" if male else "bob"
        elif stage=="elder":
            shape.Elder = 1.
            gear.head = "orion" if male else "iris"
            dyes.hair = "dcdbea"
            gear.hair = "swept" if male else "coiled"
            gear.facewear = "beard" if male else "glasses"
        elif gear.head in ["iris","orion","piper"]:
            gear.head = "soren" if male else "head"
            gear.hair = "crop" if male else "cascade"
            gear.facewear = ""
    if Stature.age(shape)=="adult":
        if male and gear.head not in ["kestrel","soren","wolf"]:
            gear.head = "soren"
            gear.hair = "crop"
            shape.Build = .74
        if female and gear.head in ["kestrel","soren"]:
            gear.head = "rhea"
            gear.hair = "ponytail"
            shape.Build = .13
            shape.Frame = .11
            shape.Height = 171.
            dyes.erase("skin")
    if key=="wolf":
        gear.head="wolf"
        gear.hair="mane"
        gear.facewear=""
        if stage=="child":
            gear.weapon=""
    var cm := centimetres(raw)
    if cm!=0.:
        shape.Height = cm
    elif word(text,["so sinh","baby"]):
        shape.Height = 60.
    elif word(text,["cao lon","rat cao","tall"]):
        shape.Height = 144. if stage=="child" else 191.
    elif word(text,["thap be","nho nhan","thap lun","petite"]):
        shape.Height = 112. if stage=="child" else 151.
    for face in FACES:
        if word(text,[face]):
            gear.head = FACES[face]
    if word(text,["tan nhang","freckles"]) and Stature.age(shape)=="adult":
        gear.head = "rhea"
    if word(text,["the thao","vai rong","khoe khoan","luc luong","co bap","athletic","manh me","muscular","broad shoulders"]):
        shape.merge(BUILDS.strong,true)
    if word(text,["manh mai","gay","thon tha","thon gon","slim","lean"]):
        shape.merge(BUILDS.lean,true)
    if word(text,["day dan","dam nguoi","map map","mum mim","day minh","tron tria","stocky","heavyset","curvy"]):
        shape.merge(BUILDS.broad,true)
    if word(text,["eo thon","eo nho","slim waist"]): shape.Waist = -.79
    if word(text,["mat tron","bau binh","round face"]): shape.Cheeks = .94
    if word(text,["mat thon","mat trai xoan","mat goc canh","oval face"]): shape.Cheeks = -.72
    if word(text,["cam nhon","chin nhon","pointed chin"]): shape.Jaw = -.8
    if word(text,["ham vuong","mat vuong","mat goc canh","square jaw"]): shape.Jaw = .91
    if word(text,["mat to","big eyes","wide eyes"]): shape.Eyes = .78
    if word(text,["mat hep","mat nho","narrow eyes"]): shape.Eyes = -.77
    if word(text,["mui cao","mui thang","song mui cao","high nose bridge"]): shape.Bridge=.91
    if word(text,["mui thap","mui nho","low nose bridge"]): shape.Bridge=-.73
    if word(text,["hoc mat sau","mat sau","deep set eyes"]): shape.Sockets=.88
    if word(text,["hoc mat nong","shallow sockets"]): shape.Sockets=-.65
    if word(text,["mat xa nhau","mat cach xa","wide set eyes"]): shape.Spacing=.9
    if word(text,["mat gan nhau","mat sat nhau","close set eyes"]): shape.Spacing=-.82
    if word(text,["mieng rong","moi day","full lips","wide mouth"]): shape.Mouth=.84
    if word(text,["mieng nho","moi mong","thin lips","small mouth"]): shape.Mouth=-.72
    if word(text,["cam dai","chin dai","long chin"]): shape.Chin=.83
    if word(text,["cam ngan","chin ngan","short chin"]): shape.Chin=-.84
    if word(text,["may xech","cau may","angry brows"]): shape.Brows=.86
    if word(text,["may ru","may cup","downturned brows"]): shape.Brows=-.82
    if word(text,["cuoi","mim cuoi","smile","smiling"]): shape.Smile=.86
    if word(text,["nghiem nghi","lanh lung","stern","frown"]): shape.Smile=-.81
    if word(text,["da trang","da sang","fair skin"]): dyes.skin = "ffe2d1"
    if word(text,["da ram","ram nang","tan skin","da ngam"]): dyes.skin = "c88861"
    if word(text,["da nau","brown skin"]): dyes.skin = "a86549"
    if word(text,["da den","da sam","dark skin"]): dyes.skin = "774333"
    return shape
