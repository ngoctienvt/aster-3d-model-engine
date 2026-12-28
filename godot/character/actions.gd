extends RefCounted
# Stable game-facing names; the remaining clips keep their original source IDs.
const NAMES := {
    "Sprint_Loop":"Run","Sword_Idle":"Guard","Sword_Attack":"Slash","Sword_Regular_Combo":"Combo",
    "Sword_Heavy_Combo":"HeavyCombo","Sword_Block":"Block","Roll":"Dodge","Hit_Chest":"Hit",
    "Spell_Simple_Shoot":"Cast","Spell_Simple_Idle_Loop":"Charge","Spell_Simple_Enter":"Focus",
    "Spell_Simple_Exit":"Release","Walk_Carry_Loop":"Carry","Consume":"Drink","PickUp_Table":"PickUp",
    "Hit_Knockback":"Fall","LayToIdle":"GetUp","Sword_Dash":"Dash","OverhandThrow":"Throw",
    "Death01":"Death","Jog_Fwd_Loop":"Jog"
}
const LABELS := {
    "Idle":"Đứng","Walk":"Đi bộ","Salute":"Chào","Run":"Chạy nhanh","Jog":"Chạy chậm",
    "Guard":"Thế kiếm","Slash":"Chém","Combo":"Liên kích","HeavyCombo":"Liên kích nặng",
    "Block":"Đỡ kiếm","Dodge":"Lăn né","Hit":"Trúng đòn","Cast":"Phóng phép","Charge":"Tụ phép",
    "Focus":"Vào thế phép","Release":"Thu phép","Carry":"Đi bưng đồ","Drink":"Uống","PickUp":"Nhặt trên bàn",
    "Fall":"Ngã ngửa","GetUp":"Đứng dậy","Dash":"Lướt kiếm","Throw":"Ném","Death":"Gục ngã",
    "Thrust":"Đâm tới","WalkGuard":"Đi thủ kiếm","WalkCast":"Đi phóng phép","WalkCharge":"Đi tụ phép",
    "Draw":"Rút kiếm","Sheathe":"Tra kiếm","TurnLeft":"Quay trái","TurnRight":"Quay phải",
    "SetDown":"Đặt xuống","StaffGuard":"Giữ trượng hai tay"
}
const EVENTS := {
    "Slash":{"hit":[.26]},"Thrust":{"hit":[.47]},"Combo":{"hit":[.08,.24,.52]},
    "HeavyCombo":{"hit":[.09,.27,.42,.59]},"Cast":{"cast":[.4]},"WalkCast":{"cast":[.4]},
    "Throw":{"release":[.28]},"PickUp":{"grasp":[.32]},"SetDown":{"release":[.68]},
    "Drink":{"sip":[.52]},"Draw":{"draw":[.32]},"Sheathe":{"sheathe":[.68]},
    "Walk":{"step_left":[0.0],"step_right":[.5]},
    "Run":{"step_left":[.087],"step_right":[.647]},
    "Jog":{"step_left":[.062],"step_right":[.562]}
}
const PLANTED := ["Guard","Charge","Focus","Cast","Release","Hit","Drink","PickUp","SetDown","Thrust","StaffGuard","Draw","Sheathe"]
const FREE := ["Jump_Loop","NinjaJump_Idle_Loop","Swim_Fwd_Loop","Swim_Idle_Loop","Driving_Loop",
    "Death","Dodge","Fall","GetUp","ClimbUp_1m","Slide_Loop","Slide_Exit","Slide_Start"]
static func description(lib: AnimationLibrary) -> Dictionary:
    var info := {}
    for key in lib.get_animation_list():
        var a := lib.get_animation(key)
        info[key]={"seconds":snappedf(a.length,.001),"loop":a.loop_mode!=Animation.LOOP_NONE,
            "events":EVENTS.get(key,{}),"label":LABELS.get(key,key),"source":a.get_meta("source","Aster")}
    return info
