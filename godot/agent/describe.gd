extends RefCounted
const Slots = preload("res://character/slots.gd")
const Person = preload("res://agent/person.gd")
const LETTERS = {"a":"áàảạãăắằẵẳặâấầẩẫậ","e":"éèẻẽẹêếềểễệ","i":"íìỉĩị",
    "o":"óòỏõọôốồổỗộơớờởỡợ","u":"úùủũụưứừửữự","y":"ýỳỷỹỵ","d":"đ"}
const COLORS = {
    "xanh ngoc":"1faf9f","xanh la":"3d9566","xanh luc":"349463","xanh duong":"396ccd",
    "xanh bien":"1964aa","xanh dam":"233264","do ruou":"8d2341","do tham":"9e2544",
    "xanh":"319ddb","tim":"8752b4","hong":"f38fa9","den":"19172c","bach kim":"eee9ee",
    "trang":"eceaf6","bac":"becce5","vang":"ffc057","kim":"f9c57e","dong":"a45c35",
    "nau":"713e37","do":"b62941","cam":"db6f37","xam":"8294a5","lam":"2983ca",
    "teal":"1faf9f","green":"338961","blue":"3481d8","purple":"8555bc","pink":"e477a6",
    "white":"edeaff","black":"19172c","silver":"bccce5","gold":"f2c06e","brown":"713e37",
    "blonde":"f9ca82","red":"bf3148","orange":"db6f37","navy":"253456","grey":"8294a5"}
const SUBJECTS = {"hair":["toc","mai toc","hair"],"iris":["mat","eyes","eye"],
    "fabric":["trang phuc","vay","ao","ao da","quan ao","outfit","skirt","dress","armor","jacket","giap","ao giap","choang","tunic","coat"],
    "gold":["kim loai","vien","metal","trim","hoa van"]}
const LOADOUT := {
    "tail":{"brush":["duoi soi","duoi cao","duoi xu","duoi bong","wolf tail","fox tail","plume tail","brush tail"]},
    "neck":{"scarf":["khan choang","khan quang","khan co","khan do","scarf"]},
    "weapon":{"greatsword":["dai kiem","kiem lon","trong kiem","greatsword","great sword"],
        "dagger":["dao gam","dao ngan","kiem ngan","dagger","knife"],
        "halberd":["thuong","giao","kich","halberd","spear","lance"],
        "staff":["truong","gay phep","gay than","staff","wand"],
        "hammer":["bua","chuy","hammer","mace"],"bow":["cung","bow","longbow"],
        "saber":["kiem","dao","guom","sword","saber","sabre"]},
    "offhand":{"shield":["khien","moc","shield"],"book":["sach","sach phep","grimoire","book"],"fan":["quat","fan"]},
    "back":{"wings":["canh thien than","co canh","doi canh","deo canh","canh trang","wings"],
        "quiver":["ong ten","tube ten","bao ten","quiver"]},
    "facewear":{"glasses":["kinh","mat kinh","glasses","spectacles"],"beard":["rau","rau dai","beard"]},
    "pouch":{"satchel":["tui","tui da","tui hong","satchel","pouch","bag"]},
    "top":{"nomad":["ao du muc","nomad"],"smock":["ao rong","ao hoc viec","smock"],"cuirass":["ao giap","giap tam","giap bac","plate armor","cuirass"],
        "arcana":["ao phap su","ao choang tim","ao phep","arcana","robe"],
        "jerkin":["ao da","jerkin","leather armor"],"silk":["giao linh","silk"],"jabot":["jabot"],"tunic":["tunic","ao bach nguyet"]},
    "boots":{"paws":["chan soi","clawed feet","paws"]},
    "skirt":{"hakama":["quan vo","hakama"],"cuisses":["giap chan","quan giap","cuisses"],"slacks":["quan ong rong","quan tube rong","quan vai","slacks"],
        "breeches":["quan dai","quan da","trousers","pants","breeches"],"lotus":["vay dai","long skirt"],"pleats":["vay ngan","short skirt"]},
    "arms":{"gauntlets":["gang vuot","wolf gloves"],"plate-arms":["giap tay","gauntlets"],"bracers":["bao tay","bracers"],"sleeves":["tay dai","long sleeves"],
        "bells":["tay loe","bell sleeves"]}
}
const REMOVE = {"hair":["toc","hair"],"tail":["duoi soi","duoi cao","duoi","tail","wolf tail","fox tail"],"neck":["khan quang","khan choang","khan","scarf"],
    "facewear":["rau","kinh","beard","glasses"],"weapon":["vu khi","weapon","kiem","cung","truong","dao","sword","staff","bow","bua","thuong","dai kiem","dagger","hammer","halberd","greatsword"],
    "offhand":["tay phu","khien","sach","quat","shield","book","fan","offhand"],
    "back":["canh","doi canh","ong ten","tube ten","quiver","wings"],"pouch":["tui","tui hong","satchel","pouch"],
    "jewels":["trang suc","tram","khuyen tai","jewels"],"arms":["tay ao","gang","sleeves"],
    "shoulders":["giap vai","giap","shoulders","armor"],"belt":["that lung","dai lung","belt"],
    "boots":["giay","ung","boots"],"train":["ta ao","ao choang","ta dai","cape","train"],
    "skirt":["vay","skirt"],"top":["ao ngoai","ao","top"]}

static func normalize(text: String) -> String:
    var out := text.to_lower()
    for symbol in ",.;:!?/\n-":
        out = out.replace(symbol," ")
    out=" "+" ".join(out.split(" ",false))+" "
    var words := {"cằm":"chin","cầm":"hold","trưởng thành":"adult","thường":"usual","thương":"spear",
        "đồ":"outfit","ống":"tube","trường":"school","năm":"year","cùng":"and","giả":"scholar",
        "vũ khí":"vu khi","pháp trượng":"staff"}
    for k in words:
        out=out.replace(" "+k+" "," "+words[k]+" ")
    for k in LETTERS:
        for letter in LETTERS[k]:
            out = out.replace(letter,k)
    return out

static func has_word(text: String, options: Array) -> bool:
    for word in options:
        if text.contains(" "+word+" "):
            return true
    return false

static func color(text: String) -> String:
    # Unaccented "cam" in chin descriptions is not the colour orange.
    text=text.replace(" cam dai "," ").replace(" cam ngan "," ").replace(" cam nhon "," ")
    for word in text.split(" ",false):
        if word.begins_with("#") and word.length()==7 and Color.html_is_valid(word):
            return word.substr(1)
    for word in COLORS:
        if text.contains(" "+word+" "):
            return COLORS[word]
    return ""

static func make(prompt: String) -> Dictionary:
    if prompt.strip_edges().is_empty() or prompt.length()>1024:
        return {}
    var text := normalize(prompt)
    var preset := Person.preset(text.replace(" duoi soi "," tail ").replace(" wolf tail "," tail "))
    if has_word(text,["nu kiem khach ban hien thuc","lian","semi realistic swordswoman"]):
        preset="lian"
    if has_word(text,["tien tu chibi","chibi tien tu","chibi xianxia","linh tieu","xian"]):
        preset="xian"
    if has_word(text,["luc thanh ha","thuy mac","ink wash"]):
        preset="ink"
    if has_word(text,["shorekeeper","shore keeper"]):
        preset="shorekeeper"
    var gear := Slots.outfit(preset)
    var colors := Slots.palette(preset)
    var shape := Person.interpret(text,prompt,preset,gear,colors)
    if not preload("res://character/stature.gd").compatible(shape):
        return {}
    var positive := text.replace(" kiem lam "," ranger ").replace(" truong thanh "," adult ")
    positive = positive.replace(" giao linh "," hanfu ").replace(" trang suc "," jewel ").replace(" giap vai "," shoulder ")
    for slot in LOADOUT:
        for item in LOADOUT[slot]:
            if has_word(positive,LOADOUT[slot][item]):
                gear[slot] = item
                break
    if gear.weapon=="bow" and gear.back=="":
        gear.back="quiver"
    # Bind each colour to the nearest preceding feature, or the adjective in English.
    var regex := RegEx.create_from_string("(?<![a-z])(mai toc|toc|hair|mat|eyes?|trang phuc|vay|quan ao|ao giap|ao da|giap|ao|choang|da|skin|outfit|skirt|dress|armor|jacket|tunic|coat|kim loai|vien|metal|trim|hoa van)(?![a-z])")
    var chunks := regex.search_all(text)
    for i in chunks.size():
        var word := chunks[i].get_string()
        var start := chunks[i].get_end()
        var stop := chunks[i+1].get_start() if i+1<chunks.size() else text.length()
        var before := chunks[i-1].get_end() if i>0 else 0
        var english := word in ["eyes","eye","hair","outfit","skirt","dress","armor","jacket","tunic","coat","metal","trim"]
        var hue := color(text.substr(before,chunks[i].get_start()-before)) if english else color(text.substr(start,stop-start))
        if hue!="":
            for key in SUBJECTS:
                if word in SUBJECTS[key]:
                    colors[key]=hue
    if has_word(text,["toc ngan","bob","short hair","short black hair","short red hair"]) or RegEx.create_from_string(r"\btoc (?:\w+ ){0,2}ngan\b").search(text):
        gear.hair = "bob"
    if has_word(text,["toc dai","long hair","long silver hair","dai muot","dai ngang lung"]) or RegEx.create_from_string(r"\btoc (?:den|bac|vang|do|xanh|hong|nau|tim|trang) dai (?!kiem)").search(text):
        gear.hair = "cascade"
    if has_word(text,["toc bach kim dai","long blonde hair","long black hair"]):
        gear.hair="cascade"
    if has_word(text,["toc tem","dau dinh","toc gon","crop","cropped"]):
        gear.hair = "crop"
    if has_word(text,["duoi ngua","buoc cao","ponytail"]):
        gear.hair = "ponytail"
    if has_word(text,["ao choang","ta ao","train","cape"]):
        gear.train = "train"
    if has_word(text,["vay do","vay hong","red skirt","canh hong"]):
        gear.skirt = "petals"
    if has_word(text,["ung cao","giay cao","ky binh","tall boots"]):
        gear.boots = "riders"
    if has_word(text,["giap vai","hiep si","knight"]):
        gear.shoulders = "aegis" if preset!="dawn" else "garnet"
    if has_word(text,["bui","song hoan","buns"]):
        gear.hair="buns"
    if has_word(text,["toc vuot nguoc","vuot nguoc","toc vuot","swept"]):
        gear.hair="swept"
    if has_word(text,["bui cai tram","bui cao","chignon","coiled"]):
        gear.hair="coiled"
    if has_word(text,["mu buom","butterfly hood"]):
        gear.jewels="tide-veil"
    if has_word(text,["toc suong","mist bob"]):
        gear.hair="anime-mist"
    if has_word(text,["vong bac","vong co bac","silver torc","silver choker"]):
        gear.neck="tide-collar"
    if has_word(text,["tram ngoc","kep toc","tram cai","pins"]):
        gear.jewels="pins"
    if has_word(text,["silktail","toc duoi ngua soi"]):
        gear.hair="silktail"
    if gear.head=="anime" and gear.hair in ["cascade","buns","bob"]:
        gear.hair="anime-"+gear.hair
    if gear.head=="anime":
        if has_word(text,["toc tet","bim toc","braided","braid","plaits"]):
            gear.hair="anime-plait"
        if has_word(text,["toc vuot nguoc","bui cao","high bun","swept back"]):
            gear.hair="anime-swept"
        if has_word(text,["ao khoac bat doi xung","ao vat lech","asymmetric coat","asymmetrical coat"]):
            gear.top="anime-coat"
        if has_word(text,["vay xoe","vay canh xoe","flared skirt"]):
            gear.skirt="anime-flare"
        if has_word(text,["dai vai dai","dai lua dai","long ribbon","streamers"]):
            gear.train="anime-streamers"
        if has_word(text,["tram sao","kep toc hinh sao","star pin","star clip"]):
            gear.jewels="anime-pin"
    var cleaned := text
    for key in REMOVE:
        for word in REMOVE[key]:
            for prefix in ["khong mac ","khong co ","khong ","bo ","thao ","no ","without "]:
                var phrase: String = " "+prefix+word+" "
                if cleaned.contains(phrase):
                    gear[key]=""
                    cleaned = cleaned.replace(phrase," ")
    var specified: Array[String]=[]
    for slot in ["arms","shoulders","belt","train","back","boots","weapon","offhand","jewels","facewear","top","skirt","hair","neck"]:
        if slot in LOADOUT:
            var mentioned := false
            for names in LOADOUT[slot].values():
                if has_word(positive,names):
                    mentioned=true
                    break
            if mentioned:
                specified.append(slot)
                continue
        if (slot=="jewels" and gear.jewels=="anime-pin") or (slot=="skirt" and gear.skirt=="anime-flare"):
            specified.append(slot)
            continue
        if has_word(text,REMOVE.get(slot,[])) or (slot=="train" and has_word(text,["dai vai dai","dai lua dai","long ribbon","streamers"])):
            specified.append(slot)
    return {"outfit":Slots.fitted(gear,shape),"dyes":colors,"input":"text","proportions":shape,"specified":specified,
        "height_source":"text" if Person.centimetres(prompt)>0. else "preset"}
