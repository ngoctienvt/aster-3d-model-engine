extends RefCounted
const Batch := preload("res://agent/batch.gd")
const EXAMPLES := {
    "soi-tuyet":"Sói tuyết cao 176 cm, khăn quàng đỏ, dao găm",
    "ti-hon":"Bé gái cao 60 cm, tóc đen ngắn, áo xanh, quần ống rộng, túi đeo hông",
    "hoc-viec":"Bé trai 8 tuổi cao 125 cm áo học việc xanh ngọc, quần dài, đeo túi da",
    "ve-binh":"Nam chiến binh cao 190 cm vai rộng mặc giáp bạc cầm đại kiếm và khiên",
    "ong-lao":"Ông lão 70 tuổi cao 165 cm tóc bạc cầm trượng và sách phép",
    "cung-thu":"Nữ cung thủ trưởng thành cao 168 cm có tàn nhang, tóc nâu đuôi ngựa, mặc áo da xanh lá, quần dài, cung, ống tên và túi da",
    "thien-su":"Nữ hiệp sĩ cao 1m72, tóc bạch kim dài, mắt tím, giáp bạc, đôi cánh, cầm kiếm và khiên",
    "violet":"Tóc đen ngắn, mắt tím, váy đỏ, không tà áo, tháo giáp vai"
}

static func render(room: Node3D, args: PackedStringArray) -> int:
    if args.size()!=2:
        return 2
    for label in EXAMPLES:
        var input:=PackedStringArray(["--name",label,"--text",EXAMPLES[label]])
        if await Batch.run(room.actor,input,room)!=0:
            return 1
    var image:=PackedStringArray(["--name","ngoc-lan","--image",args[1]])
    return await Batch.run(room.actor,image,room)
