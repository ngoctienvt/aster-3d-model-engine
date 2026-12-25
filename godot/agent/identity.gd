extends RefCounted
const LIMITS := {"Cheeks":.77,"Eyes":.68,"Jaw":.75,"Bridge":.86,"Sockets":.74,"Spacing":.71,
    "Mouth":.82,"Chin":.73,"Brows":.76}

# A seed varies unassigned dimensions. Explicit instructions always win.
static func generate(shape: Dictionary, number: int, keep_existing:=true) -> Dictionary:
    var rng:=RandomNumberGenerator.new()
    rng.seed=number
    var result:=shape.duplicate()
    for key in LIMITS:
        var amount:=rng.randf_range(-float(LIMITS[key]),float(LIMITS[key]))
        if not keep_existing or not shape.has(key):
            result[key]=snappedf(amount,.01)
    return result
