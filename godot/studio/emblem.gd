extends Control
var icon := "star"
const TINT = Color("e7c894")
const SHAPES = {
    "tail":[[3,6,5,12,9,16,14,15,17,12,18,5,12,8,10,11,8,8,3,6]],
    "neck":[[4,4,16,4,17,8,4,10,3,5],[6,10,4,17,9,15,11,9],[10,12,15,17,14,10]],
    "head":[[3,14,5,6,10,3,16,5,18,16,13,13,12,8,7,14,6,18,3,17],[4,14,10,19,15,16]],
    "facewear":[[1,7,8,7,8,11,5,14,2,12,1,7],[8,8,12,8],[12,7,19,7,18,12,15,14,12,11,12,7]],
    "weapon":[[6,12,14,3,18,2,17,6,8,14],[4,10,10,16],[7,13,2,18],[2,16,4,18]],
    "offhand":[[10,2,18,5,17,12,14,16,10,19,6,16,3,12,2,5,10,2],[10,5,10,15],[6,9,14,9]],
    "back":[[9,16,7,9,2,5,2,9,5,14,9,16],[11,16,13,9,18,5,18,9,15,14,11,16]],
    "pouch":[[3,6,17,6,17,17,3,17,3,6],[7,6,7,3,13,3,13,6],[3,9,10,12,17,9]],
    "jewels":[[10,1,16,7,10,15,4,7,10,1],[4,7,16,7],[10,15,10,19]],
    "top":[[7,2,2,5,3,10,5,9,5,18,15,18,15,9,17,10,18,5,13,2,10,6,7,2],[5,13,15,13]],
    "arms":[[4,3,16,3,13,15,10,18,7,15,4,3],[5,6,15,6],[7,12,10,15,13,12]],
    "shoulders":[[2,14,4,7,9,4,14,5,18,9,18,13,12,13,7,17,2,14],[3,11,7,13,13,10,18,10]],
    "skirt":[[7,3,13,3,18,16,10,18,2,16,7,3],[7,6,13,6],[9,6,7,17],[11,6,13,17]],
    "belt":[[1,7,7,7,10,5,13,7,19,7,19,13,13,13,10,15,7,13,1,13,1,7],[7,7,7,13],[13,7,13,13]],
    "train":[[6,3,14,3,19,17,12,16,10,19,8,16,1,17,6,3],[8,4,6,15],[12,4,14,15]],
    "boots":[[6,2,14,2,13,12,18,15,18,18,5,18,7,11,6,2],[6,5,14,5],[7,11,13,11]],
}

func _init(kind: String="star", side:=24) -> void:
    icon = kind
    custom_minimum_size = Vector2(side,side)
    mouse_filter = MOUSE_FILTER_IGNORE

func _draw() -> void:
    var length := minf(size.x,size.y)
    var origin := (size-Vector2.ONE*length)*.5
    var center := size*.5
    if icon=="star":
        for i in 8:
            var a := i*PI/4
            var r := .48 if i%2==0 else .302
            var tip := center+Vector2.UP.rotated(a)*length*r
            var base := center+Vector2.UP.rotated(a-.66)*length*.119
            draw_colored_polygon(PackedVector2Array([base,tip,center]),TINT)
            draw_line(tip,center+Vector2.UP.rotated(a+.66)*length*.119,TINT,1.2,true)
        draw_arc(center,length*.337,0,TAU,64,TINT,1.,true)
        return
    for coords in SHAPES["head" if icon=="hair" else icon]:
        var pts := PackedVector2Array()
        for i in range(0,coords.size(),2):
            pts.append(origin+Vector2(coords[i],coords[i+1])*length/20)
        draw_polyline(pts,TINT,1.35,true)
