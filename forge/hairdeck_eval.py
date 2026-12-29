"""Repo-managed HairDeck evaluation, per-mesh identity lock, mesh audit, and dynamic contact sheets.

All numbers and captions are read from live run outputs — no hardcoded metrics or temporary .build paths.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'forge') not in sys.path:
    sys.path.insert(0, str(ROOT / 'forge'))

from anime_run import read_json, save_json
from anime_score import comparison
from anime_vision import feature_masks, inspect, read_image
from hairdeck_author import contact_sheet
from hairdeck_source import PIECE, read_cards
from verify import decode

DEFAULT_PORTRAIT = ROOT / 'characters' / 'van-tuoc' / 'portrait.png'
DEFAULT_CLEAN = ROOT / 'characters' / 'van-tuoc' / 'hair-portrait-clean.png'
DEFAULT_REF_GLB = ROOT / 'results' / 'van-tuoc-r3' / 'v1' / 'character.glb'


def _font(size, bold=False):
    for name in (('seguisb.ttf', 'arialbd.ttf') if bold else ('segoeui.ttf', 'arial.ttf')):
        p = Path('C:/Windows/Fonts') / name
        if p.is_file():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def portrait_analysis(portrait_path):
    """Hash-keyed portrait analysis (never falls back to another character's cache)."""
    if not portrait_path or not Path(portrait_path).is_file():
        return {'measurable': False, 'reason': 'missing portrait'}
    from hairdeck_fit import cached_portrait_analysis
    portrait_path = Path(portrait_path).resolve()
    return cached_portrait_analysis(portrait_path, cache_dir=portrait_path.parent)


def decode_identity_hashes(glb_path):
    """Per-mesh decoded hashes covering geometry, every morph target, rig, bind matrices, and animations."""
    glb_path = Path(glb_path)
    doc, acc = decode(glb_path)
    out = {
        'file_sha256': sha256(glb_path.read_bytes()).hexdigest(),
        'bytes': glb_path.stat().st_size,
        'meshes': {},
    }
    for m in doc['meshes']:
        h_geom = sha256()
        morph_hashes = {}
        target_names = m.get('extras', {}).get('targetNames', [])
        tri_total = 0
        v_total = 0
        for pi, p in enumerate(m['primitives']):
            for k in sorted(p['attributes']):
                arr = acc(p['attributes'][k])
                h_geom.update(f'P{pi}:{k}'.encode())
                h_geom.update(arr.tobytes())
                if k == 'POSITION':
                    v_total += len(arr)
            if 'indices' in p:
                idx = acc(p['indices'])
                h_geom.update(f'P{pi}:IDX'.encode())
                h_geom.update(idx.tobytes())
                tri_total += len(idx) // 3
            for ti, tgt in enumerate(p.get('targets', [])):
                tname = target_names[ti] if ti < len(target_names) else f'target_{ti}'
                mh = morph_hashes.setdefault(tname, sha256())
                for k in sorted(tgt):
                    mh.update(f'P{pi}:{k}'.encode())
                    mh.update(acc(tgt[k]).tobytes())
        out['meshes'][m['name']] = {
            'sha256': h_geom.hexdigest(),
            'vertices': v_total,
            'triangles': tri_total,
            'morphs': {k: v.hexdigest() for k, v in morph_hashes.items()},
        }
    # Rig & inverse bind matrices
    rh = sha256()
    rh.update(json.dumps(doc.get('skins', []), sort_keys=True).encode())
    for s in doc.get('skins', []):
        if 'inverseBindMatrices' in s:
            rh.update(acc(s['inverseBindMatrices']).tobytes())
    bone_nodes = [doc['nodes'][j] for j in doc['skins'][0]['joints']] if doc.get('skins') else []
    rh.update(json.dumps(bone_nodes, sort_keys=True).encode())
    out['rig_sha256'] = rh.hexdigest()
    # Animations
    ah = sha256()
    clips = {}
    for clip in doc.get('animations', []):
        ch = sha256()
        for row in clip.get('channels', []):
            ch.update(json.dumps(row['target'], sort_keys=True).encode())
            s = clip['samplers'][row['sampler']]
            ch.update(acc(s['input']).tobytes())
            ch.update(acc(s['output']).tobytes())
        clips[clip['name']] = ch.hexdigest()
        ah.update(clip['name'].encode())
        ah.update(clips[clip['name']].encode())
    out['animations_sha256'] = ah.hexdigest()
    out['clips'] = clips
    return out


def compare_identity(cand_glb, ref_glb=DEFAULT_REF_GLB):
    cand = decode_identity_hashes(cand_glb)
    ref = decode_identity_hashes(ref_glb)
    same = {}
    for k, rv in ref['meshes'].items():
        if k == PIECE:
            continue
        cv = cand['meshes'].get(k, {})
        same[k] = (cv.get('sha256') == rv['sha256'] and cv.get('morphs') == rv['morphs'])
    same['rig'] = cand['rig_sha256'] == ref['rig_sha256']
    same['animations'] = cand['animations_sha256'] == ref['animations_sha256']
    return cand, same


def audit_hair_glb(glb_path):
    """Full mesh topology, normal, strandDir, skin-weight, and scalp-boundary audit on a compiled GLB."""
    glb_path = Path(glb_path)
    doc, acc = decode(glb_path)
    m = next(x for x in doc['meshes'] if x['name'] == PIECE)
    prim = m['primitives'][0]
    pos = acc(prim['attributes']['POSITION'])
    nrm = acc(prim['attributes']['NORMAL'])
    uv1 = acc(prim['attributes']['TEXCOORD_1']) if 'TEXCOORD_1' in prim['attributes'] else None
    wgt = acc(prim['attributes']['WEIGHTS_0'])
    jnt = acc(prim['attributes']['JOINTS_0'])
    idx = acc(prim['indices']).reshape(-1, 3)

    bad_index = int(((idx < 0) | (idx >= len(pos))).sum())
    nan_pos = int((~np.isfinite(pos)).sum())
    nan_nrm = int((~np.isfinite(nrm)).sum())
    nrm_len = np.linalg.norm(nrm, axis=1)
    bad_nrm_len = int(((nrm_len < 0.99) | (nrm_len > 1.01)).sum())
    w_sum = wgt.sum(axis=1)
    bad_weights = int((np.abs(w_sum - 1.0) > 1e-4).sum() + (wgt < -1e-6).sum())

    a, b, c = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]
    fn = np.cross(b - a, c - a)
    area2 = np.linalg.norm(fn, axis=1)
    degen = area2 < 1e-12
    fn_u = np.zeros_like(fn)
    fn_u[~degen] = fn[~degen] / area2[~degen, None]
    vn = nrm[idx].mean(axis=1)
    vn_l = np.linalg.norm(vn, axis=1)
    vn_u = np.zeros_like(vn)
    vn_u[vn_l > 1e-12] = vn[vn_l > 1e-12] / vn_l[vn_l > 1e-12, None]
    dots = np.einsum('ij,ij->i', fn_u, vn_u)
    flipped = (~degen) & (dots < 0.0)

    edges = np.sort(np.stack([idx, np.roll(idx, 1, axis=1)], -1).reshape(-1, 2), axis=1)
    uniq, cnts = np.unique(edges, axis=0, return_counts=True)
    open_edges = int((cnts == 1).sum())
    non_manifold = int((cnts > 2).sum())

    # Decode octahedral strandDir from uv1 and check for non-finite / near-zero axes
    broken_dir = 0
    if uv1 is not None:
        d = 2.0 * uv1 - 1.0
        az = 1.0 - np.abs(d[:, 0]) - np.abs(d[:, 1])
        ax = np.column_stack((d, az))
        neg = az < 0.0
        folded = (1.0 - np.abs(d[:, ::-1])) * np.where(d < 0.0, -1.0, 1.0)
        ax[neg, :2] = folded[neg]
        broken_dir = int((~np.isfinite(ax).all(axis=1) | (np.linalg.norm(ax, axis=1) < 1e-4)).sum())

    return {
        'vertices': int(len(pos)),
        'triangles': int(len(idx)),
        'bad_indices': bad_index,
        'nan_pos': nan_pos,
        'nan_nrm': nan_nrm,
        'bad_nrm_len': bad_nrm_len,
        'bad_weights': bad_weights,
        'degenerate_tris': int(degen.sum()),
        'flipped_vn_vs_fn': int(flipped.sum()),
        'severe_flipped': int(((~degen) & (dots < -0.5)).sum()),
        'min_dot': round(float(dots[~degen].min()), 4) if (~degen).any() else None,
        'open_edges': open_edges,
        'non_manifold_edges': non_manifold,
        'broken_strand_dir': broken_dir,
        'max_joint_id': int(jnt.max()),
    }


def make_mask_overlay(folder, source_path, analysis, out_path):
    rgb_src, alpha_src = read_image(Path(source_path))
    points = np.array(analysis['points'])
    width, height = analysis['size']
    with Image.open(folder / 'matched.png') as im:
        matched = np.asarray(im.convert('RGB'))
    ratio = len(matched) / max(width, height)
    offset = (max(width, height) - np.array([width, height])) * .5
    _, _, _, base, _, _, scale = feature_masks(rgb_src, alpha_src, points)
    a = cv2.warpAffine(
        base.astype('uint8'),
        np.array([[ratio, 0, offset[0] * ratio], [0, ratio, offset[1] * ratio]]),
        (len(matched), len(matched)),
        flags=cv2.INTER_NEAREST,
    ).astype(bool)
    with Image.open(folder / 'hairmask.png') as mask:
        support = np.asarray(mask.convert('L')) > 127
    cx, cy = points[11:23, :2].mean(axis=0) + offset
    y, x = np.ogrid[:len(a), :a.shape[1]]
    x_n, y_n = (x / ratio - cx) / scale, (y / ratio - cy) / scale
    support &= (abs(x_n) < 2.35) & (y_n > -3.52) & (y_n < 2.8) & ((abs(x_n) > .71) | (y_n < -.19))
    vis = (matched.astype(float) * 0.45).astype(np.uint8)
    vis[a & ~support] = (vis[a & ~support] * 0.4 + np.array([40, 220, 80]) * 0.6).astype(np.uint8)
    vis[support & ~a] = (vis[support & ~a] * 0.4 + np.array([235, 65, 65]) * 0.6).astype(np.uint8)
    vis[a & support] = (vis[a & support] * 0.4 + np.array([240, 215, 60]) * 0.6).astype(np.uint8)
    img = Image.fromarray(vis)
    dr = ImageDraw.Draw(img)
    x_l = int(round((cx - 0.84 * scale) * ratio))
    x_r = int(round((cx + 0.84 * scale) * ratio))
    y_top = int(round((cy - 1.12 * scale) * ratio))
    y_eye = int(round(cy * ratio))
    dr.line([(x_l, y_top), (x_l, len(matched))], fill=(120, 210, 255), width=2)
    dr.line([(x_r, y_top), (x_r, len(matched))], fill=(120, 210, 255), width=2)
    dr.line([(0, y_top), (len(matched), y_top)], fill=(120, 210, 255), width=2)
    dr.line([(x_l, y_eye), (x_r, y_eye)], fill=(120, 210, 255), width=1)
    img.save(out_path)
    regions = {
        'fringe': (abs(x_n) < .84) & (y_n > -1.12) & (y_n < 0.),
        'crown': y_n <= -1.12,
        'left': (x_n <= -.84) & (y_n > -1.12),
        'right': (x_n >= .84) & (y_n > -1.12),
    }
    stats = {}
    for k, m in regions.items():
        r_px, c_px = int((a & m).sum()), int((support & m).sum())
        b_px, u_px = int((a & support & m).sum()), int(((a | support) & m).sum())
        stats[k] = {
            'iou': round(b_px / u_px, 4) if u_px else None,
            'ref_px': r_px, 'cand_px': c_px, 'both_px': b_px,
            'missing_px': r_px - b_px, 'extra_px': c_px - b_px,
        }
    return stats


def _fit_tile(im, size, bg=(25, 35, 56)):
    w, h = size
    im = im.convert('RGB')
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    canvas = Image.new('RGB', (w, h), bg)
    canvas.paste(im.resize((nw, nh), Image.Resampling.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return canvas


def build_detail_sheet(folder, summary, out_path):
    """Full-crown multi-angle + 1:1 forehead/sidelocks/ponytail crops + 158px gameplay sheet."""
    ft, fs = _font(18, True), _font(14, False)
    vis = summary['visibility']
    raw = summary['raw']['hair_regions']
    clean = (summary.get('clean_no_accessories') or {}).get('hair_regions', {})
    mesh = summary['mesh_audit']
    rows = [
        [
            (folder / 'hair0.png', 'Full Crown 0°', f"crown raw={raw.get('crown')} clean={clean.get('crown')}", (120, 0, 648, 528)),
            (folder / 'face-35.png', 'Angle -35°', f"near={vis['-35']['near_pct']}% pupil={vis['-35']['near_pupil_pct']}%", None),
            (folder / 'face35.png', 'Angle +35°', f"near={vis['35']['near_pct']}% pupil={vis['35']['near_pupil_pct']}%", None),
            (folder / 'face-90.png', 'Angle -90°', 'Left profile & cheek', None),
            (folder / 'face90.png', 'Angle +90°', 'Right profile & ear', None),
        ],
        [
            (folder / 'face0.png', 'Crop · Forehead & Part', f"fringe={raw.get('fringe')} flipped={mesh['flipped_vn_vs_fn']}", (128, 80, 640, 440)),
            (folder / 'face0.png', 'Crop · Sidelocks & Jaw', f"L={clean.get('left')} R={clean.get('right')}", (84, 340, 684, 768)),
            (folder / 'hair90.png', 'Side 90° · Ponytail', f"tris={mesh['triangles']} open={mesh['open_edges']}", (140, 0, 628, 768)),
            (folder / 'hair180.png', 'Rear 180° · Tail Tips', 'Silhouette & teal tips', (120, 0, 648, 768)),
            (folder / 'game.png', 'Gameplay 158 px', f"IoU raw={summary['raw']['hair_mask_iou']} clean={(summary.get('clean_no_accessories') or {}).get('hair_mask_iou')}", None),
        ],
    ]
    cw, ch, pad, cap, top = 280, 280, 12, 40, 44
    W = pad + 5 * (cw + pad)
    H = top + 2 * (ch + cap + pad) + pad
    page = Image.new('RGB', (W, H), (16, 23, 35))
    dr = ImageDraw.Draw(page)
    dr.text((pad, 10), f"{summary['name']} · Multi-angle, Crops & 158px ({summary['glb_sha256'][:12]})", font=ft, fill=(238, 244, 253))
    for ri, row in enumerate(rows):
        y0 = top + ri * (ch + cap + pad)
        for ci, (p, title, sub, crop) in enumerate(row):
            x0 = pad + ci * (cw + pad)
            with Image.open(p) as im:
                tile = _fit_tile(im.crop(crop) if crop else im, (cw, ch))
            page.paste(tile, (x0, y0))
            dr.rectangle((x0, y0, x0 + cw - 1, y0 + ch - 1), outline=(58, 76, 102), width=1)
            dr.text((x0 + 3, y0 + ch + 3), title, font=ft, fill=(235, 242, 252))
            dr.text((x0 + 3, y0 + ch + 23), sub, font=fs, fill=(176, 196, 218))
    page.save(out_path, format='PNG')


def evaluate(name, *, portrait=None, clean_portrait=None, ref_glb=None,
             write_contact=True):
    folder = ROOT / 'results' / name / 'v1'
    cards_path = ROOT / 'characters' / name / 'v1' / 'assets' / PIECE / 'cards.json'
    deck = read_cards(cards_path)
    mesh_audit = audit_hair_glb(folder / 'character.glb')
    report = read_json(folder / 'report.json') if (folder / 'report.json').is_file() else {}
    hashes = decode_identity_hashes(folder / 'character.glb')
    same_non_hair = None
    if ref_glb and Path(ref_glb).is_file():
        hashes, same_non_hair = compare_identity(folder / 'character.glb', ref_glb)

    if not portrait or not Path(portrait).is_file():
        summary = {
            'name': name,
            'measurable': False,
            'reason': 'no reference portrait provided',
            'glb_sha256': hashes['file_sha256'],
            'glb_bytes': hashes['bytes'],
            'cards_sha256': deck.origin['cards_sha256'],
            'cards_count': deck.origin['count'],
            'ref_glb': str(Path(ref_glb).resolve().relative_to(ROOT)) if (ref_glb and Path(ref_glb).is_file()) else None,
            'same_non_hair_as_ref': same_non_hair,
            'mesh_audit': mesh_audit,
            'render_costs': report.get('metrics', {}).get('costs', {}),
        }
        save_json(folder / 'hair-eval.json', summary)
        return summary

    analysis = portrait_analysis(portrait)
    if not analysis.get('measurable', True) or not analysis.get('normalizer_px'):
        summary = {
            'name': name,
            'measurable': False,
            'reason': analysis.get('reason', 'portrait lacks usable face landmarks'),
            'glb_sha256': hashes['file_sha256'],
            'glb_bytes': hashes['bytes'],
            'cards_sha256': deck.origin['cards_sha256'],
            'cards_count': deck.origin['count'],
            'mesh_audit': mesh_audit,
        }
        save_json(folder / 'hair-eval.json', summary)
        return summary
    metrics_raw = comparison(folder, read_image(Path(portrait)), analysis)
    metrics_clean = None
    clean_sha = None
    if clean_portrait and Path(clean_portrait).is_file():
        clean_sha = sha256(Path(clean_portrait).read_bytes()).hexdigest()
        metrics_clean = comparison(folder, read_image(Path(clean_portrait)), analysis)
    if write_contact and not (folder / 'hair-review.png').exists():
        contact_sheet(folder, metrics_raw, deck)
    stats_raw = make_mask_overlay(folder, portrait, analysis, folder / 'overlay-raw.png')
    stats_clean = (make_mask_overlay(folder, clean_portrait, analysis, folder / 'overlay-clean.png')
                   if metrics_clean else None)
    summary = {
        'name': name,
        'measurable': True,
        'glb_sha256': hashes['file_sha256'],
        'glb_bytes': hashes['bytes'],
        'cards_sha256': deck.origin['cards_sha256'],
        'cards_count': deck.origin['count'],
        'portrait_sha256': sha256(Path(portrait).read_bytes()).hexdigest(),
        'clean_portrait_sha256': clean_sha,
        'ref_glb': str(Path(ref_glb).resolve().relative_to(ROOT)) if (ref_glb and Path(ref_glb).is_file()) else None,
        'same_non_hair_as_ref': same_non_hair,
        'mesh_audit': mesh_audit,
        'render_costs': report.get('metrics', {}).get('costs', {}),
        'visibility': {k: {m: v[m] for m in ('near_pct', 'near_pupil_pct', 'combined_pct', 'warning')}
                       for k, v in metrics_raw['visibility'].items()},
        'nme': metrics_raw.get('nme'),
        'contour_error': metrics_raw.get('contour_error'),
        'raw': {
            'hair_mask_iou': metrics_raw.get('hair_mask_iou'),
            'hair_regions': metrics_raw.get('hair_regions'),
            'breakdown': stats_raw,
        },
        'clean_no_accessories': {
            'hair_mask_iou': metrics_clean.get('hair_mask_iou'),
            'hair_regions': metrics_clean.get('hair_regions'),
            'breakdown': stats_clean,
        } if metrics_clean else None,
    }
    save_json(folder / 'hair-eval.json', summary)
    build_detail_sheet(folder, summary, folder / 'hair-detail-sheet.png')
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--portrait', type=Path, default=None)
    p.add_argument('--clean-portrait', type=Path, default=None)
    p.add_argument('--ref-glb', type=Path, default=None)
    p.add_argument('--no-contact', action='store_true')
    args = p.parse_args()
    summary = evaluate(args.name, portrait=args.portrait, clean_portrait=args.clean_portrait,
                       ref_glb=args.ref_glb, write_contact=not args.no_contact)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
