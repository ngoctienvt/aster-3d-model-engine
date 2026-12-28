"""Source bone names and T-pose validation. No convention inferred from filenames."""
import re
from collections import Counter
import numpy as np
from rig import BONES

# Keep SOMA indices at column 2 for the existing pose importer.
MAP = {'Hips': ('pelvis','Hips',0,'Hips'), 'Spine': ('spine_01','Spine',1,'Spine'),
       'Chest': ('spine_03','Spine2',3,'Chest'), 'Neck': ('neck_01','Neck',4,'Neck'),
       'Head': ('Head','Head',6,'Head')}
OPTIONAL = {}
for side, prefix, arm, leg in [('L','Left',11,67),('R','Right',39,72)]:
    suffix = '_'+side.lower()
    for key, ual, mix, idx, human in [
        ('Clavicle','clavicle','Shoulder',arm,'Shoulder'), ('Arm','upperarm','Arm',arm+1,'UpperArm'),
        ('Elbow','lowerarm','ForeArm',arm+2,'LowerArm'), ('Wrist','hand','Hand',arm+3,'Hand'),
        ('Thigh','thigh','UpLeg',leg,'UpperLeg'), ('Knee','calf','Leg',leg+1,'LowerLeg'),
        ('Foot','foot','Foot',leg+2,'Foot')]:
        MAP[key+side] = ual+suffix, prefix+mix, idx, prefix+human
    OPTIONAL['Toe'+side] = ('ball'+suffix, prefix+'ToeBase', prefix+'Toes')
    for finger in ['Thumb','Index','Middle','Ring','Little']:
        mix = 'Pinky' if finger=='Little' else finger
        joints = ('Metacarpal','Proximal','Distal') if finger=='Thumb' else ('Proximal','Intermediate','Distal')
        for k, joint in enumerate(joints,1):
            OPTIONAL[f'{finger}{k}{side}'] = (f'{mix.lower()}_0{k}{suffix}',f'{prefix}Hand{mix}{k}',prefix+finger+joint)


def identify(nodes):
    labels = [re.sub(r'^mixamorig\d*[:_]?','',node.get('name',''),flags=re.I) for node in nodes]
    names = {name: i for i,name in enumerate(labels) if name}
    profiles = [('UAL',0),('Mixamo',1),('Godot Humanoid',3)]
    family, col = max(profiles, key=lambda pair: sum(row[pair[1]] in names for row in MAP.values()))
    missing = [row[col] for row in MAP.values() if row[col] not in names]
    if missing:
        raise ValueError(f"{family} missing required joints: "+', '.join(missing))
    ids = {key:names[row[col]] for key,row in MAP.items()}
    missing_optional = []
    for key, aliases in OPTIONAL.items():
        # Prefer this rig's convention but accept exports with mixed optional names.
        alias = next((a for a in (aliases[min(col,2)],*aliases) if a in names),None)
        if alias:
            ids[key] = names[alias]
        else:
            missing_optional.append(aliases[min(col,2)])
    counts = Counter(labels)
    duplicate = [labels[i] for i in ids.values() if counts[labels[i]]>1]
    if duplicate:
        raise ValueError(f"{family} ambiguous joints: "+', '.join(duplicate))
    print(f"RIG {family} mapped={len(ids)} optional_missing={','.join(missing_optional) or '-'}")
    return ids, family


def check_ancestry(ids, parents):
    for name, idx in ids.items():
        parent = BONES[name][0]
        while parent and parent not in ids:
            parent = BONES[parent][0]
        chain = set()
        while idx in parents:
            if idx in chain or len(chain)>256:
                raise ValueError('Cyclic or too deep skeleton at '+name)
            chain.add(idx)
            idx = parents[idx]
        if parent and ids[parent]!=idx and ids[parent] not in chain:
            raise ValueError(f"Expected {name} below {parent}")


def check_rest(rest):
    def point(k):
        return rest[k][1]

    if any(not all(np.isfinite(a).all() for a in v) or np.any(v[2]<=0.) for v in rest.values()):
        raise ValueError("Non-finite or reflected rest transform")
    height = point('Hips')[1]
    if not .3<height<2. or not height<point('Chest')[1]<point('Head')[1]:
        raise ValueError("Expected metre scale, hips below chest and head, Y up")
    sign = np.sign((point('WristL')-point('ArmL'))[0])
    for side,direction in [('L',sign),('R',-sign)]:
        arm = point('Wrist'+side)-point('Arm'+side)
        if not .25<=direction*arm[0]<height*1.25 or np.linalg.norm(arm[1:])>min(.2,abs(arm[0])*.36):
            raise ValueError(f"Expected T pose, arms along X on side {side}")
        if not point('Thigh'+side)[1]>point('Knee'+side)[1]>point('Foot'+side)[1]:
            raise ValueError(f"Expected upright legs on side {side}")
    print(f"REST hips_m={height:.4f} head_m={point('Head')[1]:.4f} up=Y left={sign:+.0f}X")
    return sign
