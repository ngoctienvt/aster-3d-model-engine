extends RefCounted
const Vision = preload("res://agent/vision.gd")
const Slots = preload("res://character/slots.gd")
const Cues = preload("res://agent/anime-cues.gd")
const WEIGHTS = "res://agent/classifier.json"
static var model := {}

static func load_model() -> bool:
    if not model.is_empty():
        return true
    var data = JSON.parse_string(FileAccess.get_file_as_string(WEIGHTS))
    if not data is Dictionary or data.get("version")!=2 or data.get("layers",[]).size()!=3:
        push_error("Missing or incompatible visual classifier")
        return false
    var width := int(data.input)
    var out := 0
    for key in data.labels:
        if key not in Slots.OPTIONS or data.labels[key]!=Slots.OPTIONS[key].slice(0,data.labels[key].size()):
            push_error("Rebuild classifier for slot "+key)
            return false
        out+=data.labels[key].size()
    for layer in data.layers:
        layer.bias=Marshalls.base64_to_raw(layer.bias).to_float32_array()
        layer.weights=Marshalls.base64_to_raw(layer.weights).to_float32_array()
        if layer.weights.size()!=width*layer.bias.size():
            return false
        width=layer.bias.size()
    if width!=out:
        return false
    model=data
    return true

static func trained_choices() -> Dictionary:
    return model.labels.duplicate(true) if load_model() else {}

static func image_choices() -> Dictionary:
    var labels:=trained_choices()
    for slot in Cues.LABELS:
        if slot not in labels:
            labels[slot]=[]
        for piece in Cues.LABELS[slot]:
            if piece in Slots.OPTIONS[slot] and piece not in labels[slot]:
                labels[slot].append(piece)
    return labels

static func classify(features: PackedFloat32Array) -> Dictionary:
    if not load_model() or features.size()!=int(model.input):
        return {}
    var x := features
    for i in model.layers.size():
        var layer: Dictionary = model.layers[i]
        var weights: PackedFloat32Array = layer.weights
        var y: PackedFloat32Array = layer.bias.duplicate()
        var cursor:=0
        for j in y.size():
            var a:=y[j]
            for k in x.size():
                a+=x[k]*weights[cursor]
                cursor+=1
            y[j]=maxf(a,0.) if i<2 else a
        x=y
    var choices := {}
    var scores := {}
    var offset:=0
    for key in model.labels:
        var options: Array = model.labels[key]
        var best:=0
        for i in options.size():
            if x[offset+i]>x[offset+best]:
                best=i
        var total:=0.
        for i in options.size():
            total+=exp(x[offset+i]-x[offset+best])
        scores[key]=snappedf(1./total,.001)
        choices[key]=options[best]
        offset+=options.size()
    return {"choices":choices,"scores":scores}

static func predict(image: Image) -> Dictionary:
    var cues:=Cues.inspect(image)
    var input := Vision.features(image)
    if input.is_empty():
        return {}
    var prediction := classify(input.features)
    if prediction.is_empty():
        return {}
    var options: Dictionary = prediction.choices
    var scores: Dictionary = prediction.scores
    var colors: Dictionary = input.dyes
    var studio := "reference" in input
    var key := "tide"
    var index := {"jabot":"dawn","silk":"jade","jerkin":"ranger","cuirass":"warden","smock":"page","arcana":"magus"}
    if options.top in index:
        key=index[options.top]
    if key=="ranger" and options.hair in ["crop","swept"] and options.weapon!="bow":
        key="scout"
    if options.facewear=="beard" and options.top=="arcana":
        key="sage"
    if studio:
        var features: Dictionary = input.reference
        if features.coverage<.04:
            return {}
        if features.full_length and features.coverage>.41 and features.folding_fan:
            key="jade"
            colors.iris="794532"
        elif scores.top<.69:
            var hue:=Color(colors.get("fabric","167886")).h
            key="dawn" if hue<.086 or hue>.82 else "tide"
    var gear := Slots.outfit(key)
    var shape := Slots.profile(key)
    for slot in options:
        var threshold:=.48 if slot in ["top","hair","arms","skirt","boots"] else .62
        if studio:
            threshold=.71 if slot in ["hair","top","arms","skirt","boots"] else .85
            # Large heads or a close crop move the hands outside the learned regions.
            if input.reference.head_fill>.40 and input.reference.coverage>.60 and slot in ["weapon","offhand","back","train","facewear","pouch"]:
                threshold=1.01
        if scores[slot]>=threshold:
            if options[slot]=="" and slot in ["top","skirt"]:
                continue
            gear[slot]=options[slot]
        elif slot in ["weapon","offhand","back","facewear","pouch","train"]:
            gear[slot]=""
    if studio and input.reference.folding_fan:
        gear.offhand="fan"
        if key=="jade" and input.reference.full_length:
            gear.top="silk"
            gear.skirt="lotus"
            gear.arms="bells"
    if gear.hair=="buns":
        gear.jewels="pins"
    elif gear.jewels=="pins":
        gear.jewels=""
    if studio and key=="jade":
        gear.hair="buns"
        gear.jewels="pins"
    if studio and key in ["tide","dawn"] and input.reference.long_hair and scores.hair<.6:
        gear.hair="cascade"
    Cues.refine(cues,gear,colors,scores)
    if cues.get("anime",false):
        shape={"Height":165.,"Cranium":.31,"Frame":-.24,"Almond":.39}
        key=""
    var evidence: Dictionary=input.get("reference",{})
    evidence.merge(cues,false)
    return {"outfit":Slots.fitted(gear,shape),"dyes":colors,"input":"image",
        "proportions":shape,"mode":"studio" if studio else "flat","preset_hint":key,
        "height_source":"proposed" if key=="" else "preset","scores":scores,"image_cues":evidence}

static func make(path: String) -> Dictionary:
    var img := Vision.load_image(path)
    return predict(img) if img!=null else {}
