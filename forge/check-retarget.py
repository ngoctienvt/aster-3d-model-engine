"""Check naming, symmetry and sparse tracks on a local, licensed UAL GLB."""
import argparse
import gzip
import json
from pathlib import Path
import struct
import tempfile

from retarget import MAP, OPTIONAL, glb, convert


def write_clip(path, doc, binary):
    header = json.dumps(doc, separators=(',', ':')).encode()
    header += b' ' * (-len(header) % 4)
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 20+len(header)+len(binary),
                                 len(header), b'JSON') + header + binary)


def expect_error(path, *required):
    try:
        next(glb(path))
    except ValueError as error:
        if all(term in str(error) for term in required):
            print("REJECT", error)
            return
        raise
    raise AssertionError(f"Expected rejection {required}")


def run(src, dest):
    data = src.read_bytes()
    end = 20+struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:end])
    clip = next(a for a in doc['animations'] if a['name']=='Idle_Loop')
    doc['animations'] = [clip]
    ids = {node['name']: i for i, node in enumerate(doc['nodes']) if 'name' in node}
    nodes = doc['nodes']
    names = {k: ids[row[0]] for k, row in {**MAP, **OPTIONAL}.items()}
    write_clip(dest, doc, data[end:])
    reference = convert(*next(glb(dest)))['tracks']
    if len(reference)!=52:
        raise AssertionError("Need 19 core joints, 32 optional and root translation")
    bridge = (Path(__file__).resolve().parents[1]/'godot/character/humanoid.gd').read_text(encoding='utf8')
    profile = json.loads(bridge.split('const PROFILE_MAP := ')[1].split('}')[0].rstrip().rstrip(',')+'}')
    for kind in ('Godot','Mixamo'):
        for target, bone in profile.items():
            if bone!='Root':
                mix = MAP[bone][1] if bone in MAP else OPTIONAL[bone][1]
                nodes[names[bone]]['name'] = target if kind=='Godot' else 'mixamorig2:'+mix
        write_clip(dest, doc, data[end:])
        label, *motion = next(glb(dest))
        if convert(label,*motion)['tracks']!=reference:
            raise AssertionError(kind+' changed the motion')
        if label != ('Idle_Loop' if kind=='Godot' else 'MixamoAction'):
            raise AssertionError(label)
        print(kind, "51 joint names, identical tracks")
    clip['channels'] = [c for c in clip['channels'] if not (
        c['target']['path']=='rotation' and c['target']['node'] in {names['ToeL'],names['Index1R']})]
    write_clip(dest, doc, data[end:])
    sparse = convert(*next(glb(dest)))['tracks']
    if set(reference)-set(sparse)!={'Index1R','ToeL'} or sparse['Index2R']!=reference['Index2R']:
        raise AssertionError("Unanimated optional joints must yield to the runtime solver")
    wrist = nodes[names['WristR']]
    original = wrist['translation']
    wrist['translation'] = [0.,3.,0.]
    write_clip(dest, doc, data[end:])
    expect_error(dest, 'T pose')
    wrist['translation'] = [.55,0.,.55]
    write_clip(dest, doc, data[end:])
    expect_error(dest, 'T pose')
    wrist['translation'] = original
    for bone in ('Chest','WristL','KneeR'):
        nodes[names[bone]]['name'] = 'Removed'+bone
    write_clip(dest, doc, data[end:])
    expect_error(dest, 'Mixamo','Spine2','LeftHand','RightLeg')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('glb', type=Path)
    args.add_argument('--compare', nargs=2, type=Path, help='previous and new .json.gz')
    opts = args.parse_args()
    with tempfile.TemporaryDirectory(dir=opts.glb.parent) as directory:
        run(opts.glb, Path(directory)/'clip.glb')
    if opts.compare:
        old, new = (json.loads(gzip.decompress(p.read_bytes())) for p in opts.compare)
        if old!=new:
            raise AssertionError("Retargeted library changed")
        print("Identical clips",len(old))
    print("RETARGET_TEST passed")
