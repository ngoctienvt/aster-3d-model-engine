extends RefCounted
# Redistribute time, never discard poses. Keep hit frames and clip boundaries fixed.
const Actions=preload("res://character/actions.gd")
const FAST := ["Slash","Combo","HeavyCombo","Dash","Melee_Hook","Throw","Sword_Regular_A","Sword_Regular_B","Sword_Regular_C"]
const CHAIN := ["Hips","Spine","Chest","Clavicle","Arm","Elbow","Wrist"]

static func travel(clip: Animation,side: String,count: int) -> PackedFloat64Array:
    var tracks: Array[int]=[]
    for bone in CHAIN:
        var name: String=bone if bone in ["Hips","Spine","Chest"] else bone+side
        var index:=clip.find_track(NodePath("Rig:"+name),Animation.TYPE_ROTATION_3D)
        if index<0 or clip.track_get_key_count(index)!=count:
            return PackedFloat64Array()
        tracks.append(index)
    var result:=PackedFloat64Array()
    var prev: Array=[]
    for i in count:
        var rot:=Quaternion.IDENTITY
        var step:=0.
        for j in tracks.size():
            rot=(rot*clip.track_get_key_value(tracks[j],i)).normalized()
            if i==0:
                prev.append(rot)
            else:
                step=maxf(step,rot.angle_to(prev[j]))
                prev[j]=rot
        if i>0:
            result.append(step)
    return result

static func score(work: PackedFloat64Array,times: PackedFloat64Array) -> float:
    var peak:=0.
    for j in work.size():
        peak=maxf(peak,work[j]/(times[j+1]-times[j]))
    return peak

static func refine(clip: Animation) -> void:
    if clip.resource_name not in FAST:
        return
    # Split a fast segment at contact so redistributing its neighbours keeps the hit pose.
    var original_count:=clip.track_get_key_count(0)
    var anchors: Array[int]=[0]
    for markers in Actions.EVENTS.get(clip.resource_name,{}).values():
        for t in markers:
            var time: float=t*clip.length
            for i in clip.get_track_count():
                if clip.track_get_key_count(i)<original_count:
                    continue
                if clip.track_get_type(i)==Animation.TYPE_POSITION_3D:
                    clip.position_track_insert_key(i,time,clip.position_track_interpolate(i,time))
                else:
                    clip.rotation_track_insert_key(i,time,clip.rotation_track_interpolate(i,time))
            anchors.append(clip.track_find_key(0,time,Animation.FIND_MODE_APPROX))
    var count:=clip.track_get_key_count(0)
    var work:=travel(clip,"L",count)
    var other:=travel(clip,"R",count)
    if work.is_empty() or other.size()!=work.size():
        return
    var times:=PackedFloat64Array()
    for i in count:
        times.append(clip.track_get_key_time(0,i))
        if i<count-1:
            work[i]=maxf(work[i],other[i])
    var before:=score(work,times)
    if before<deg_to_rad(30.)*60.:
        return
    anchors.append(count-1)
    anchors.sort()
    var best:=times.duplicate()
    var best_score:=before
    for strength in [.35,.55,.7]:
        var trial:=times.duplicate()
        for j in range(1,anchors.size()):
            var start:=anchors[j-1]
            var end:=anchors[j]
            if end-start<2:
                continue
            var total:=0.
            for i in range(start,end):
                total+=work[i]
            if total<.001:
                continue
            var elapsed:=0.
            for i in range(start+1,end):
                elapsed+=work[i-1]
                var target:=lerpf(times[start],times[end],elapsed/total)
                trial[i]=lerpf(times[i],clampf(target,times[i]-.09,times[i]+.09),strength)
        var value:=score(work,trial)
        if value<best_score:
            best=trial
            best_score=value
    # Local redistribution handles a short acceleration inside a long recovery.
    var local:=times.duplicate()
    for iteration in 8:
        for j in range(1,count-1):
            if j in anchors:
                continue
            var fraction:=(work[j-1]+.15)/(work[j-1]+work[j]+.3)
            var t:=lerpf(local[j-1],local[j+1],fraction)
            local[j]=clampf(t,times[j]-.075,times[j]+.075)
        var value:=score(work,local)
        if value<best_score:
            best=local.duplicate()
            best_score=value
    if best_score>=before*.98:
        return
    # Reinsert in two passes so keys cannot overwrite their neighbours.
    for track in clip.get_track_count():
        if clip.track_get_key_count(track)!=count:
            continue
        for i in range(1,count-1):
            if best[i]<times[i]:
                clip.track_set_key_time(track,i,best[i])
        for i in range(count-2,0,-1):
            if best[i]>times[i]:
                clip.track_set_key_time(track,i,best[i])
    print("REFINE ",clip.resource_name," peak deg/s ",roundi(rad_to_deg(before))," -> ",roundi(rad_to_deg(best_score)))
