extends RefCounted

const OPTIONS := {
    "body": ["body"],
    "head": ["head","dahlia","mei","rhea","kestrel","soren","piper","orion","iris","wolf"],
    "hair": ["cascade","bob","buns","crop","ponytail","swept","coiled","mane"],
    "jewels": ["compass","pins",""],
    "top": ["tunic","jabot","silk","jerkin","cuirass","arcana","smock","","nomad"],
    "arms": ["cloud","ember","bells","bracers","plate-arms","sleeves","","gauntlets"],
    "shoulders": ["aegis","garnet",""],
    "skirt": ["pleats","petals","lotus","breeches","cuisses","slacks","","hakama"],
    "belt": ["belt",""], "train": ["train",""], "boots": ["greaves","riders","","paws"],
    "weapon": ["saber","greatsword","dagger","staff","halberd","hammer","bow",""],
    "offhand": ["shield","fan","book",""],
    "back": ["quiver","wings",""], "pouch": ["satchel",""], "facewear":["glasses","beard",""],
    "tail":["brush",""], "neck":["scarf",""],
}
const PRESETS := {
    "tide": ["head","cascade","compass","tunic","cloud","aegis","pleats","belt","train","greaves"],
    "dawn": ["dahlia","bob","compass","jabot","ember","garnet","petals","belt","","riders","saber"],
    "jade": ["mei","buns","pins","silk","bells","","lotus","belt","","greaves","","fan"],
    "warden": ["kestrel","swept","","cuirass","plate-arms","aegis","cuisses","belt","","greaves","greatsword","shield"],
    "ranger": ["rhea","ponytail","","jerkin","bracers","","breeches","belt","","riders","bow","","quiver","satchel"],
    "magus": ["iris","coiled","compass","arcana","bells","","lotus","belt","","riders","staff","book","","","glasses"],
    "page": ["piper","bob","","smock","sleeves","","slacks","","","greaves","","","","satchel"],
    "sage": ["orion","swept","","arcana","bracers","","breeches","belt","","riders","staff","book","","","beard"],
    "scout": ["soren","crop","","jerkin","bracers","","breeches","belt","","riders","dagger","","","satchel"],
    "tiny": ["piper","crop","","smock","sleeves","","slacks","","","riders"],
    "wolf": ["wolf","mane","","nomad","gauntlets","","hakama","","","paws","dagger","","","satchel","","brush","scarf"],
    "base": ["head","cascade"],
}
const MATERIALS := ["cloth","face","hair","skin","eyes","ink","lashes","gold","crystal","steel","fur","silk","leather","denim"]
const DYES := ["hair","iris","fabric","gold","skin"]

static func palette(key: String) -> Dictionary:
    match key:
        "wolf": return {"iris":"f6af32","skin":"dbdfeb","fabric":"29385b"}
        "dawn": return {"hair":"652740","iris":"e59040"}
        "jade": return {"hair":"2b242f","iris":"84452f"}
        "warden": return {"hair":"333448","iris":"6499dd","skin":"d59776"}
        "ranger": return {"hair":"973c22","iris":"429f72","skin":"eab38a"}
        "magus": return {"hair":"dad9e6","iris":"ad64d9","fabric":"603797"}
        "sage": return {"hair":"d8d7df","iris":"9c7541","fabric":"384667","skin":"e5af90"}
        "scout": return {"hair":"493129","iris":"539685","fabric":"2c6955","skin":"bf815e"}
        "tiny": return {"hair":"663738","iris":"80571f","fabric":"aa4b36"}
        "page": return {"hair":"4c3030","iris":"339780","fabric":"388780"}
        _: return {}

static func profile(key: String) -> Dictionary:
    match key:
        "wolf": return {"Height":176.,"Build":.82,"Frame":.52,"Waist":.35,"Cranium":.63,"Legs":-.53}
        "dawn": return {"Height":169.,"Frame":-.28,"Eyes":-.13,"Waist":-.24}
        "jade": return {"Height":163.,"Frame":-.28,"Cheeks":.23}
        "warden": return {"Height":189.,"Build":1.,"Frame":.82,"Jaw":.31}
        "ranger": return {"Height":171.,"Frame":-.18,"Build":.27,"Waist":-.19}
        "magus": return {"Height":158.,"Elder":1.,"Cheeks":-.41,"Eyes":-.12}
        "sage": return {"Height":165.,"Elder":1.,"Build":.65,"Cheeks":-.42,"Eyes":-.15}
        "scout": return {"Height":178.,"Build":.72,"Frame":.14,"Jaw":.27}
        "tiny": return {"Height":60.,"Junior":1.,"Cheeks":.52,"Eyes":.24}
        "page": return {"Height":127.,"Junior":1.,"Eyes":.21}
        _: return {}

static func outfit(key: String) -> Dictionary:
    var result := {}
    if key in PRESETS:
        result["body"]="body"
        var slots := OPTIONS.keys()
        var entries: Array = PRESETS[key]
        for i in range(1,slots.size()):
            result[slots[i]] = entries[i-1] if i<=entries.size() else ""
    return result

const CHILD_OPTIONS := {
    "top":["smock","jerkin","arcana","cuirass"], "arms":["sleeves","bracers","plate-arms"],
    "skirt":["slacks","breeches","cuisses"], "boots":["greaves","riders"]
}

static func choices(slot: String, shape: Dictionary) -> Array:
    if shape.get("Junior",0.)==1. and slot in CHILD_OPTIONS:
        return CHILD_OPTIONS[slot]
    return OPTIONS[slot]

static func fitted(spec: Dictionary, shape: Dictionary) -> Dictionary:
    var output := spec.duplicate()
    for slot in CHILD_OPTIONS:
        var items := choices(slot,shape)
        if output[slot] not in items:
            output[slot] = items[0]
    return output

static func valid(spec: Dictionary) -> bool:
    if spec.size()!=OPTIONS.size():
        return false
    for slot: String in OPTIONS:
        if not spec.get(slot) in OPTIONS[slot]:
            return false
    return true

static func complete(spec: Dictionary) -> Dictionary:
    var output := spec.duplicate()
    for slot in ["weapon","offhand","back","pouch","facewear","tail","neck"]:
        if not output.has(slot):
            output[slot]=""
    return output
