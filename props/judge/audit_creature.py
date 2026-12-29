"""Universal automated mesh, outline, anti-clone, and budget auditor for Aster Atelier creatures.

Usage:
  python props/judge/audit_creature.py <name> [--compare <other_name>] [--max-tris 15000] [--max-bytes 3000000]
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'props' / 'judge'))
import compare
import measure
from glb import Glb
from sheet import Sheet


def placed_bind(glb: Glb) -> list[dict]:
    """Place every mesh primitive in glTF bind space converted to Aster Z-up frame (x, -z, y)."""
    nodes = glb.doc['nodes']
    pos: dict[int, np.ndarray] = {}

    def walk(idx: int, acc: np.ndarray) -> None:
        node = nodes[idx]
        cur = acc + np.array(node.get('translation', [0.0, 0.0, 0.0]), dtype=np.float64)
        pos[idx] = cur
        for ch in node.get('children', []):
            walk(ch, cur)

    for root_idx in glb.doc['scenes'][0]['nodes']:
        walk(root_idx, np.zeros(3))

    raw_pieces = glb.pieces()
    out = []
    for idx, node in enumerate(nodes):
        if 'mesh' not in node:
            continue
        p = dict(raw_pieces[node['mesh']])
        x, y, z = pos.get(idx, np.zeros(3))
        p['v'] = p['v'] + np.array([x, -z, y], dtype=np.float64)
        p['name'] = node.get('name', f'mesh_{node["mesh"]}')
        out.append(p)
    return out


def fit_frame(pieces: list[dict], target_z: float = 1.29):
    max_z = max(float(p['v'][:, 2].max()) for p in pieces)
    scale = target_z / max(max_z, 1e-4)
    return [dict(p, v=p['v'] * scale) for p in pieces], scale


def audit_creature(name: str, compare_to: str | None = None,
                   max_tris: int = 15000, max_bytes: int = 3_000_000,
                   max_bones: int = 32) -> dict:
    char_dir = ROOT / 'characters' / name
    out_dir = ROOT / 'props' / 'out' / name / 'next'
    glb_path = out_dir / 'game' / f'{name}.glb'
    assert glb_path.is_file(), f'Missing GLB: {glb_path}'

    glb = Glb(glb_path)
    bind = placed_bind(glb)
    pieces, scale = fit_frame(bind)
    shells = {p['name']: measure.shells(p) for p in bind}
    budget = measure.budget(glb)

    outline = {}
    sheet_check = {}
    if (char_dir / 'sheet.json').is_file():
        sheet = Sheet(char_dir)
        sheet.scale /= scale
        sheet_check = sheet.consistency()
        for vname in sheet.views:
            try:
                iou, _, _ = measure.outline(pieces, sheet, vname)
                outline[vname] = round(float(iou), 4)
            except Exception as exc:
                outline[vname] = f'err:{exc}'

    overlap = {}
    if compare_to:
        ref_path = compare.newest(compare_to)
        if ref_path:
            other = Glb(ref_path).pieces()
            overlap = {k: round(float(v), 4) for k, v in compare.alike(pieces, fit_frame(other)[0]).items()}

    bounds_min = np.min([p['v'].min(0) for p in bind], axis=0)
    bounds_max = np.max([p['v'].max(0) for p in bind], axis=0)
    height_m = round(float(bounds_max[2] - bounds_min[2]), 4)

    issues = []
    for pname, s in shells.items():
        if s['open_edges'] != 0:
            issues.append(dict(severity='block', id='open-edges', part=pname, seen=s))
        if s['folded'] != 0:
            issues.append(dict(severity='block', id='folded-faces', part=pname, seen=s))
    if budget['triangles'] > max_tris:
        issues.append(dict(severity='block', id='triangles-budget', seen=budget['triangles'], limit=max_tris))
    if glb.bytes > max_bytes:
        issues.append(dict(severity='block', id='bytes-budget', seen=glb.bytes, limit=max_bytes))
    n_bones = len(glb.doc['skins'][0]['joints']) if glb.doc.get('skins') else 0
    if n_bones > max_bones:
        issues.append(dict(severity='block', id='bones-budget', seen=n_bones, limit=max_bones))
    if overlap and min(overlap.values()) >= compare.ALIKE:
        issues.append(dict(severity='block', id='too-similar', compare_to=compare_to, seen=overlap, limit=compare.ALIKE))

    blocks = [c for c in issues if c['severity'] == 'block']
    report = dict(
        character=name,
        passed=len(blocks) == 0,
        height_m=height_m,
        bounds_aster_zup=dict(min=bounds_min.round(4).tolist(), max=bounds_max.round(4).tolist()),
        budget=dict(triangles=budget['triangles'], bytes=glb.bytes, bones=n_bones,
                    max_tris=max_tris, max_bytes=max_bytes, max_bones=max_bones),
        shells=shells,
        sheet=sheet_check,
        outline_iou=outline,
        compare_to=compare_to,
        overlap=overlap,
        issues=issues,
    )
    (out_dir / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
    print(json.dumps(dict(
        character=name,
        passed=report['passed'],
        height_m=height_m,
        tris=budget['triangles'],
        kb=round(glb.bytes / 1024, 1),
        bones=n_bones,
        open_edges=sum(s['open_edges'] for s in shells.values()),
        folded=sum(s['folded'] for s in shells.values()),
        outline_iou=outline,
        overlap=overlap,
        blocks=len(blocks),
    )))
    if not report['passed']:
        for b in blocks:
            print('BLOCK:', b)
        raise SystemExit(1)
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--compare', default=None)
    ap.add_argument('--max-tris', type=int, default=15000)
    ap.add_argument('--max-bytes', type=int, default=3_000_000)
    ap.add_argument('--max-bones', type=int, default=32)
    a = ap.parse_args()
    audit_creature(a.name, a.compare, a.max_tris, a.max_bytes, a.max_bones)
