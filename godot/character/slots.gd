extends RefCounted

const OPTIONS := {
    "body": ["body"],
    "head": ["head","dahlia","mei","rhea","kestrel","soren","piper","orion","iris","wolf","lian","xian","ink-head","anime"],
    "hair": ["cascade","bob","buns","crop","ponytail","swept","coiled","mane","silktail","topknot","ink-tail",
             "ink-hair-duoi-ngua","ink-hair-xoa-dai","ink-hair-nua-bui","ink-hair-bui-doi","ink-hair-bui-cao-tram","ink-hair-tet-lech",
             "ink-hair-quan-xoa","ink-hair-bui-nho","ink-hair-duoi-ngua-nam","ink-hair-xoa-roi","ink-hair-ngan-ram","ink-hair-troc",
             "ink-hair-bui-ban-nguyet","ink-hair-hai-duoi","ink-hair-tet-doi","ink-hair-bui-gia",
             "ink-hair-bac-dai","ink-hair-toc-xoan","ink-hair-cat-ngang-vai","ink-hair-bom-ngua","anime-cascade","anime-buns","anime-bob","anime-mist","","anime-plait","anime-swept"],
    "jewels": ["compass","pins","","lotus-pin","ink-ribbon","ink-orn-quan-vang","ink-orn-tram-ngoc","ink-orn-tram-xuong","ink-orn-khan-dau",
               "ink-orn-hoa-cai","ink-orn-vong-tran","ink-orn-sung-go","tide-veil","anime-pin","ink-field-ties"],
    "top": ["tunic","jabot","silk","jerkin","cuirass","arcana","smock","","nomad","hanfu","ink-robe",
            "ink-top-dao-bao","ink-top-tong-mon","ink-top-vo-phuc","ink-top-dan-lang","ink-top-ca-sa","ink-top-ma-giao","ink-top-suon-xam",
            "ink-top-tho-san","ink-top-sat-thu","ink-top-thuong-nhan","ink-top-duoc-su","ink-top-giap-nhe","ink-top-quy-toc","tide-silk","anime-coat"],
    "arms": ["cloud","ember","bells","bracers","plate-arms","sleeves","","gauntlets","drape","ink-sleeves",
             "ink-arms-dao-bao","ink-arms-tong-mon","ink-arms-vo-phuc","ink-arms-dan-lang","ink-arms-ca-sa","ink-arms-ma-giao","ink-arms-suon-xam","tide-sleeves","ink-field-sleeves"],
    "shoulders": ["aegis","garnet","","ink-coat"],
    "skirt": ["pleats","petals","lotus","breeches","cuisses","slacks","","hakama","cloud-skirt","ink-gown",
              "ink-skirt-dao-bao","ink-skirt-tong-mon","ink-skirt-vo-phuc","ink-skirt-sat-thu","ink-skirt-tho-san","ink-skirt-dan-lang","ink-skirt-ca-sa","ink-skirt-ma-giao","ink-skirt-suon-xam","tide-hem","anime-flare","ink-field-skirt"],
    "belt": ["belt","","sash","ink-sash","ink-belt-dao-bao","ink-belt-tong-mon","ink-belt-vo-phuc","ink-belt-dan-lang","ink-belt-ma-giao","tide-cinch"],
    "train": ["train","","tide-stream","anime-streamers"], "boots": ["greaves","riders","","paws","slippers","ink-boots","tide-shoes","ink-field-shoes"],
    "weapon": ["saber","greatsword","dagger","staff","halberd","hammer","bow","","jian",
               "ink-wooden-sword","ink-dao","ink-spear","ink-staff","ink-fan","ink-umbrella","ink-chain","ink-bow"],
    "offhand": ["shield","fan","book",""],
    "back": ["quiver","wings","","ink-scabbard","ink-sheath","ink-herb-basket","ink-field-basket"],
    "pouch": ["satchel","","jade-pendant","ink-gourd","ink-beads"],
    "facewear":["glasses","beard","","ink-beard-ria-mong","ink-beard-ba-chom-dai","ink-beard-quai-non","ink-beard-de","ink-beard-bac-dai","ink-beard-lom-chom"],
    "tail":["brush",""], "neck":["scarf","","ink-mask-bit-mat","ink-mask-khan-che","ink-mask-mat-na-go","ink-mask-mat-na-ban","ink-mask-non-la","ink-mask-man-che","tide-collar"],
    "fringe": ["","ink-fringe-re-ngoi","ink-fringe-mai-thua","ink-fringe-mai-bang","ink-fringe-lech-trai","ink-fringe-vuot-nguoc","ink-fringe-hai-loc-dai","ink-fringe-ruoi-tre",
               "ink-fringe-mai-cheo-che-mat","ink-fringe-mai-ngan-lom-chom"],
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
    "lian": ["lian","silktail","","silk","bells","","lotus","belt","","greaves","saber"],
    "xian": ["xian","topknot","lotus-pin","hanfu","drape","","cloud-skirt","sash","","slippers","","","","jade-pendant"],
    "ink": ["ink-head","ink-tail","ink-ribbon","ink-robe","ink-sleeves","ink-coat","ink-gown","ink-sash","","ink-boots","","","ink-scabbard","ink-gourd"],
    "shorekeeper": ["anime","anime-mist","tide-veil","tide-silk","tide-sleeves","","tide-hem","tide-cinch","tide-stream","tide-shoes","","","","","","","tide-collar"],
    "anime-yen": ["anime","anime-cascade","","silk","bells","","lotus","belt","","greaves","","fan"],
    "anime-mai": ["anime","anime-bob","","silk","bells","","lotus","belt","","greaves","","fan"],
    "anime": ["anime","anime-buns","pins","silk","bells","","lotus","belt","","greaves","","fan"],
}
const PORTRAIT := ["dermis","auricle","cornea","lid","tear","fringe","brow","fibres","cards"]
const CHIBI := ["porcelain","chibi-skin","chibi-eye","brocade","tress","jade"]
const INK := ["ink-face","ink-skin","ink-hair","ink-cloth","ink-prop"]
const ANIME := ["anime-skin","anime-eye","anime-lid","anime-brow","anime-mouth","anime-upper","anime-lower"]
const ANIME_KEYS := ["BlinkLeft","BlinkRight","Open","Joy","Wide","ScaleLeft","ScaleRight","Tilt","Taper","Almond"]
const SATIN := ["satin","filigree","aether","tide-brocade","aura"]
const MATERIALS := ["cloth","face","hair","skin","eyes","ink","lashes","gold","crystal","steel","fur","silk","leather","denim"]+PORTRAIT+CHIBI+INK+ANIME+["anime-hair"]+SATIN
const DYES := ["hair","iris","fabric","gold","skin"]

static func palette(key: String) -> Dictionary:
    match key:
        "lian": return {"hair":"191419","iris":"542c18","skin":"f5d8bf","gold":"afbab9","fabric":"213943"}
        "xian": return {"iris":"d68a1c","skin":"ffe1ce","gold":"efc468"}
        "wolf": return {"iris":"f6af32","skin":"dbdfeb","fabric":"29385b"}
        "dawn": return {"hair":"652740","iris":"e59040"}
        "shorekeeper": return {"hair":"88ceff","skin":"ffe5ef","iris":"7560c5"}
        "anime-yen": return {"hair":"252534","iris":"c16d1d","fabric":"517a68"}
        "anime-mai": return {"hair":"60312b","iris":"19978e","fabric":"517a68"}
        "anime": return {"hair":"312b29","iris":"794532","fabric":"517a68"}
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
        "lian": return {"Height":169.,"Frame":-.18,"Cranium":-.115,"Legs":.21}
        "ink": return {"Height":168.,"Cranium":-.12,"Legs":1.,"Frame":-.6}
        "xian": return {"Height":68.,"Junior":1.,"Cranium":1.,"Legs":-.42,"Frame":-.12,"Cheeks":.28,"Eyes":.14}
        "wolf": return {"Height":176.,"Build":.82,"Frame":.52,"Waist":.35,"Cranium":.63,"Legs":-.53}
        "dawn": return {"Height":169.,"Frame":-.28,"Eyes":-.13,"Waist":-.24}
        "shorekeeper": return {"Height":168.,"Frame":-.40,"Build":-.19,"Waist":-.29,"Legs":.29,"Cranium":.45,
            "Jaw":-1.,"Eyes":-.94,"Spacing":.67,"Chin":-.96,"Cheeks":-.55,"NeckLength":-.97,"NeckWidth":-.88,"Almond":1.,"Brows":-.14,"Smile":-.075,"Mouth":-.37,
            "Bridge":-.19,"Sockets":.05,"IrisSize":-.99,"EyeTilt":-.67,"Taper":1.}
        "anime-yen": return {"Height":163.,"Frame":-.28,"Cheeks":-.48,"Jaw":.37,"Chin":.52,"Eyes":-.73,
            "Brows":.54,"Smile":-.29,"Spacing":-.4,"Bridge":.34,"Mouth":.32}
        "anime-mai": return {"Height":163.,"Frame":-.28,"Cheeks":.69,"Jaw":-.38,"Chin":-.57,"Eyes":.82,
            "Brows":-.35,"Smile":.55,"Spacing":.49,"Mouth":-.21}
        "jade","anime": return {"Height":163.,"Frame":-.28,"Cheeks":.23}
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
    "top":["smock","jerkin","arcana","cuirass","hanfu"], "arms":["sleeves","bracers","plate-arms","drape"],
    "skirt":["slacks","breeches","cuisses","cloud-skirt"], "boots":["greaves","riders","slippers"]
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
    for slot in ["fringe","weapon","offhand","back","pouch","facewear","tail","neck"]:
        if not output.has(slot):
            output[slot]=""
    return output
