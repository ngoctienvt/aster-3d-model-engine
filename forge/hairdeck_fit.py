"""General image-to-hair metrics, cache-keyed analysis, and budgeted auto-fit loop.

Strictly character-agnostic: never falls back to Van Tuoc or R3 defaults when a reference
portrait is missing or unmeasurable. Publishes fixed scoring weights before optimization.
"""
from copy import deepcopy
from hashlib import sha256
import json
import logging
import math
from pathlib import Path
import time

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

from anime_run import read_json, save_json
from anime_vision import feature_masks, inspect, read_image
from hairdeck_groups import analyze_deck, apply_region_controls, to_head_cm
from hairdeck_shape import apply_shape_controls

FIT_VERSION = 1

# Published, fixed scoring weights (never tuned post-hoc to inflate scores).
FIT_WEIGHTS = {
    'iou': 0.38,
    'region_iou': 0.24,
    'boundary': 0.26,
    'parting': 0.12,
    'edit_penalty': 0.08,
}

REGION_WEIGHTS = {
    'fringe': 0.32,
    'crown': 0.22,
    'left': 0.23,
    'right': 0.23,
}

# Hard feasibility gates: any violation disqualifies a candidate regardless of IoU.
HARD_GATES = {
    'min_pupil_pct': 60.0,
    'max_eye_warnings': 0,
    'max_flipped_tris': 0,
    'max_nan_verts': 0,
}

# Default bounded search budget (0 AI inference calls inside the adjustment loop).
DEFAULT_BUDGET = {
    'max_rounds': 4,
    'variants_per_round': 3,
    'patience': 2,
    'min_improvement': 0.0025,
}


def analysis_cache_key(image_path, *, camera_sig='default', mask_sha256='', landmarks_sig=''):
    """Collision-safe cache key binding image bytes, camera, mask, landmarks, and schema version."""
    img_bytes = Path(image_path).read_bytes()
    h = sha256()
    h.update(f'aster-hair-fit-v{FIT_VERSION}|'.encode())
    h.update(sha256(img_bytes).hexdigest().encode())
    h.update(f'|cam={camera_sig}|mask={mask_sha256}|lm={landmarks_sig}'.encode())
    return h.hexdigest()


def cached_portrait_analysis(image_path, *, cache_dir=None, camera_sig='default', mask_sha256=''):
    """Run or load portrait landmark analysis strictly keyed by content hash + version."""
    image_path = Path(image_path)
    if not image_path.is_file():
        return {'measurable': False, 'reason': f'missing portrait: {image_path}'}
    key = analysis_cache_key(image_path, camera_sig=camera_sig, mask_sha256=mask_sha256)
    img_sha = sha256(image_path.read_bytes()).hexdigest()
    cpath = (Path(cache_dir) / f'analysis-{key[:16]}.json') if cache_dir else None
    if cpath and cpath.is_file():
        saved = read_json(cpath)
        if saved.get('cache_key') == key and saved.get('image_sha256') == img_sha and saved.get('version') == FIT_VERSION:
            return saved['analysis']
    rgb, alpha = read_image(image_path)
    try:
        analysis = inspect(rgb, alpha)
    except ValueError as exc:
        return {'measurable': False, 'reason': str(exc), 'source_sha256': img_sha, 'cache_key': key}
    if not analysis or not analysis.get('normalizer_px'):
        analysis = {**(analysis or {}), 'measurable': False, 'reason': 'reference lacks two clear eyes/landmarks'}
    else:
        analysis['measurable'] = True
    analysis['source_sha256'] = img_sha
    analysis['cache_key'] = key
    if cpath:
        cpath.parent.mkdir(parents=True, exist_ok=True)
        save_json(cpath, {
            'version': FIT_VERSION,
            'cache_key': key,
            'image_sha256': img_sha,
            'analysis': analysis,
        })
    return analysis


def _boundary_mask(mask):
    m = mask.astype(np.uint8)
    if not m.any():
        return np.zeros_like(mask, dtype=bool)
    kernel = np.ones((3, 3), np.uint8)
    eroded = cv2.erode(m, kernel, iterations=1)
    return (m > 0) & (eroded == 0)


def symmetric_boundary_distance(ref_mask, cand_mask, head_width_px):
    """Bidirectional Chamfer & 95th-percentile boundary distance normalized by head width."""
    if not ref_mask.any() or not cand_mask.any() or head_width_px <= 1e-3:
        return None, None
    rb = _boundary_mask(ref_mask)
    cb = _boundary_mask(cand_mask)
    if not rb.any() or not cb.any():
        return None, None
    dt_ref = distance_transform_edt(~rb)
    dt_cand = distance_transform_edt(~cb)
    d_c2r = dt_ref[cb]
    d_r2c = dt_cand[rb]
    all_d = np.concatenate([d_c2r, d_r2c]) / float(head_width_px)
    chamfer = float(all_d.mean())
    hd95 = float(np.percentile(all_d, 95))
    return round(chamfer, 4), round(hd95, 4)


def estimate_mask_parting_norm(mask, cx, cy, scale, ratio):
    """Estimate forehead parting X normalized to [-1, 1] from the upper-forehead skin-hair notch."""
    h, w = mask.shape
    # Sample a narrow horizontal strip in the upper forehead region y_n in [-1.10, -0.55]
    y_grid, x_grid = np.ogrid[:h, :w]
    x_n = (x_grid / ratio - cx) / scale
    y_n = (y_grid / ratio - cy) / scale
    band = (np.abs(x_n) <= 0.85) & (y_n >= -1.15) & (y_n <= -0.35)
    if not band.any():
        return None, 0.0
    # Compute hair column density across x bins; the parting is the local minimum near forehead center
    ys, xs = np.nonzero(band)
    cols = np.unique(xs)
    if len(cols) < 8:
        return None, 0.0
    col_x_n = (cols / ratio - cx) / scale
    # Lowest hair coverage column inside forehead marks the parting opening
    dens = np.array([mask[ys[xs == c], c].mean() for c in cols])
    if dens.max() - dens.min() < 0.15:
        return 0.0, 0.25  # solid blunt bangs: no distinct parting notch
    best_i = int(np.argmin(dens))
    return round(float(np.clip(col_x_n[best_i], -1.0, 1.0)), 4), round(float(min(1.0, dens.max() - dens.min())), 3)


def evaluate_masks(ref_mask, cand_mask, *, analysis, ratio, offset, ignore_mask=None):
    """Compute per-region IoU, extra/missing ratios, bidirectional boundary error, and parting error.

    Purely geometry/mask-based on visible regions only. Returns measurable=False when ref_mask is empty.
    """
    if ref_mask is None or cand_mask is None or not analysis or not analysis.get('normalizer_px'):
        return {'measurable': False, 'reason': 'missing mask or face landmarks'}
    ref = np.asarray(ref_mask, dtype=bool)
    cand = np.asarray(cand_mask, dtype=bool)
    if ref.shape != cand.shape:
        raise ValueError(f'Mask shape mismatch: ref={ref.shape} vs cand={cand.shape}')
    valid = np.ones_like(ref, dtype=bool)
    if ignore_mask is not None:
        ign = np.asarray(ignore_mask, dtype=bool)
        if ign.shape != ref.shape:
            raise ValueError('ignore_mask shape mismatch')
        valid &= ~ign
    ref_v = ref & valid
    cand_v = cand & valid
    if int(ref_v.sum()) < 24:
        return {'measurable': False, 'reason': 'empty or occluded reference hair mask'}

    points = np.array(analysis['points'])
    scale = float(analysis['normalizer_px'])
    cx, cy = points[11:23, :2].mean(axis=0) + offset
    h, w = ref.shape
    yg, xg = np.ogrid[:h, :w]
    x_n = (xg / ratio - cx) / scale
    y_n = (yg / ratio - cy) / scale
    # Same canonical reference-relative support frame as anime_score.py
    frame_ok = (np.abs(x_n) < 2.35) & (y_n > -3.52) & (y_n < 2.8) & ((np.abs(x_n) > 0.71) | (y_n < -0.19))
    ref_f = ref_v & frame_ok
    cand_f = cand_v & frame_ok
    union_all = int((ref_f | cand_f).sum())
    if union_all < 24:
        return {'measurable': False, 'reason': 'no visible hair pixels inside support frame'}
    iou_all = round(float((ref_f & cand_f).sum() / union_all), 4)
    chamfer, hd95 = symmetric_boundary_distance(ref_f, cand_f, scale * ratio)

    # Centroid shift normalized by head width
    ref_c = np.array(np.nonzero(ref_f)).mean(axis=1)[::-1]
    cand_c = np.array(np.nonzero(cand_f)).mean(axis=1)[::-1] if cand_f.any() else ref_c
    centroid_err = ((cand_c - ref_c) / max(scale * ratio, 1e-3)).round(4).tolist()

    # Parting comparison on forehead
    ref_part, ref_part_conf = estimate_mask_parting_norm(ref_f, cx, cy, scale, ratio)
    cand_part, cand_part_conf = estimate_mask_parting_norm(cand_f, cx, cy, scale, ratio)
    parting_err = (
        round(abs(cand_part - ref_part), 4)
        if (ref_part is not None and cand_part is not None and ref_part_conf >= 0.35)
        else None
    )

    region_masks = {
        'fringe': (np.abs(x_n) < 0.84) & (y_n > -1.12) & (y_n < 0.0),
        'crown': y_n <= -1.12,
        'left': (x_n <= -0.84) & (y_n > -1.12),
        'right': (x_n >= 0.84) & (y_n > -1.12),
        'lower': y_n >= 0.45,
        'hairline': (np.abs(x_n) < 0.90) & (y_n > -1.20) & (y_n < -0.55),
    }
    regions = {}
    for rname, rmask in region_masks.items():
        rm = rmask & valid
        r_px = int((ref_f & rm).sum())
        c_px = int((cand_f & rm).sum())
        b_px = int((ref_f & cand_f & rm).sum())
        u_px = int(((ref_f | cand_f) & rm).sum())
        if u_px < 12:
            regions[rname] = {'visible': False, 'iou': None, 'confidence': 0.0}
            continue
        r_ch, _ = symmetric_boundary_distance(ref_f & rm, cand_f & rm, scale * ratio)
        regions[rname] = {
            'visible': True,
            'iou': round(b_px / u_px, 4),
            'boundary_err': r_ch,
            'ref_px': r_px,
            'cand_px': c_px,
            'missing_ratio': round((r_px - b_px) / max(r_px, 1), 4),
            'extra_ratio': round((c_px - b_px) / max(r_px, 1), 4),
            'confidence': round(min(1.0, r_px / max(0.08 * (scale * ratio) ** 2, 24.0)), 3),
        }

    return {
        'measurable': True,
        'iou': iou_all,
        'chamfer_head_w': chamfer,
        'hd95_head_w': hd95,
        'centroid_err': centroid_err,
        'parting_ref': ref_part,
        'parting_cand': cand_part,
        'parting_conf': ref_part_conf,
        'parting_err': parting_err,
        'regions': regions,
    }


def project_mask(mask, width, height, size):
    if mask.shape != (height, width):
        raise ValueError('Mask dimensions must match the source portrait')
    ratio = size / max(width, height)
    matrix = np.array([[ratio, 0., (size-width*ratio)/2], [0., ratio, (size-height*ratio)/2]])
    return cv2.warpAffine(mask.astype('uint8'), matrix, (size, size), flags=cv2.INTER_NEAREST).astype(bool)


def evaluate_render_folder(folder, portrait_path, *, analysis=None, clean_portrait=None, ignore_mask=None):
    """Evaluate rendered hairmask.png in `folder` against `portrait_path` (+ optional clean/ignore mask)."""
    folder = Path(folder)
    if not portrait_path or not Path(portrait_path).is_file():
        return {'measurable': False, 'reason': 'no reference portrait provided'}
    if analysis is None:
        analysis = cached_portrait_analysis(portrait_path)
    if not analysis.get('measurable'):
        return {'measurable': False, 'reason': analysis.get('reason', 'unmeasurable portrait')}

    mask_path = folder / 'hairmask.png'
    if not mask_path.is_file():
        return {'measurable': False, 'reason': f'missing candidate mask {mask_path}'}
    with Image.open(mask_path) as im:
        cand = np.asarray(im.convert('L')) > 127

    width, height = analysis['size']
    size = len(cand)
    ratio = size / max(width, height)
    offset = (max(width, height) - np.array([width, height])) * 0.5
    points = np.array(analysis['points'])

    def warp_ref(path):
        rgb, alpha = read_image(Path(path))
        _, _, _, base, _, _, _ = feature_masks(rgb, alpha, points)
        return cv2.warpAffine(
            base.astype('uint8'),
            np.array([[ratio, 0, offset[0] * ratio], [0, ratio, offset[1] * ratio]]),
            (size, size),
            flags=cv2.INTER_NEAREST,
        ).astype(bool)

    if ignore_mask is not None:
        ignore_mask = project_mask(ignore_mask, width, height, size)
    ref_raw = warp_ref(portrait_path)
    raw_eval = evaluate_masks(ref_raw, cand, analysis=analysis, ratio=ratio, offset=offset, ignore_mask=ignore_mask)
    clean_eval = None
    if clean_portrait and Path(clean_portrait).is_file():
        ref_clean = warp_ref(clean_portrait)
        clean_eval = evaluate_masks(ref_clean, cand, analysis=analysis, ratio=ratio, offset=offset, ignore_mask=ignore_mask)
    return {
        'measurable': raw_eval.get('measurable', False),
        'raw': raw_eval,
        'clean': clean_eval,
        'primary': clean_eval if (clean_eval and clean_eval.get('measurable')) else raw_eval,
    }


def edit_magnitude(hair_controls):
    """L2 distance of hair_controls from neutral (used for tie-breaking & over-edit regularization)."""
    if not hair_controls:
        return 0.0
    sq = 0.0
    for reg, params in (hair_controls.get('regions') or {}).items():
        for k, v in params.items():
            if not isinstance(v, (int, float)):
                continue
            neutral = 1.0 if k in ('width', 'length', 'spread', 'tip_taper') else 0.0
            span = 0.5 if k in ('width', 'length', 'spread', 'tip_taper') else 2.0
            sq += ((float(v) - neutral) / span) ** 2
    hl = hair_controls.get('hairline') or {}
    if isinstance(hl, dict):
        sq += (float(hl.get('forehead_height', 0.0)) / 1.5) ** 2
    clump = hair_controls.get('clump') or {}
    if isinstance(clump, dict):
        sq += (float(clump.get('sidelock_curve', 0.0)) / 1.5) ** 2
    return round(math.sqrt(sq), 4)


def check_hard_gates(*, visibility=None, mesh_audit=None, collision_hits=0, locks_ok=True):
    """Hard pass/fail filter: returns (passed: bool, violations: list[str])."""
    violations = []
    if not locks_ok:
        violations.append('lock_violation')
    if visibility:
        for ang, row in visibility.items():
            if row.get('warning'):
                violations.append(f'eye_warning_{ang}')
            pupil = row.get('near_pupil_pct')
            if pupil is not None and pupil < HARD_GATES['min_pupil_pct']:
                violations.append(f'pupil_occluded_{ang}({pupil}%)')
    if mesh_audit:
        for key in ('bad_indices','bad_nrm_len','degenerate_tris','non_manifold_edges','broken_strand_dir'):
            if mesh_audit.get(key, 0):
                violations.append(key)
        if mesh_audit.get('flipped_vn_vs_fn', 0) > HARD_GATES['max_flipped_tris']:
            violations.append(f'flipped_tris({mesh_audit["flipped_vn_vs_fn"]})')
        if (mesh_audit.get('nan_pos', 0) + mesh_audit.get('nan_nrm', 0)) > HARD_GATES['max_nan_verts']:
            violations.append('nan_geometry')
        if mesh_audit.get('bad_weights', 0) > 0:
            violations.append('bad_skin_weights')
    if collision_hits > 0:
        violations.append(f'collision_hits({collision_hits})')
    return (len(violations) == 0), violations


def score_candidate(eval_primary, *, visibility=None, mesh_audit=None, hair_controls=None,
                    collision_hits=0, locks_ok=True):
    """Composite candidate score using published FIT_WEIGHTS. Hard gate failures return -10.0."""
    passed, violations = check_hard_gates(
        visibility=visibility, mesh_audit=mesh_audit,
        collision_hits=collision_hits, locks_ok=locks_ok,
    )
    if not passed:
        return {'feasible': False, 'score': -10.0, 'violations': violations, 'edit_l2': edit_magnitude(hair_controls)}
    if not eval_primary or not eval_primary.get('measurable'):
        return {'feasible': True, 'score': None, 'violations': [], 'edit_l2': edit_magnitude(hair_controls)}

    iou = float(eval_primary.get('iou') or 0.0)
    regs = eval_primary.get('regions') or {}
    w_sum, r_acc = 0.0, 0.0
    for rname, rw in REGION_WEIGHTS.items():
        rv = regs.get(rname, {})
        if rv.get('visible') and rv.get('iou') is not None:
            w_sum += rw
            r_acc += rw * float(rv['iou'])
    reg_iou = (r_acc / w_sum) if w_sum > 0 else iou
    ch = eval_primary.get('chamfer_head_w')
    boundary_score = 1.0 - min(1.0, (float(ch) if ch is not None else 0.35) / 0.35)
    perr = eval_primary.get('parting_err')
    part_score = 1.0 - min(1.0, float(perr)) if perr is not None else 0.75
    ed = edit_magnitude(hair_controls)

    score = (
        FIT_WEIGHTS['iou'] * iou
        + FIT_WEIGHTS['region_iou'] * reg_iou
        + FIT_WEIGHTS['boundary'] * boundary_score
        + FIT_WEIGHTS['parting'] * part_score
        - FIT_WEIGHTS['edit_penalty'] * min(ed, 2.0)
    )
    return {
        'feasible': True,
        'score': round(score, 5),
        'violations': [],
        'edit_l2': ed,
        'components': {
            'iou': round(iou, 4),
            'region_iou': round(reg_iou, 4),
            'boundary_score': round(boundary_score, 4),
            'part_score': round(part_score, 4),
        },
    }


def _fast_project_hair_mask(deck, *, size=192, analysis, proportions=None):
    """Fast orthographic front mask rasterizer in head cm for cheap inner-loop screening (<15 ms)."""
    pts_all = [to_head_cm(seq[:, :3], proportions=proportions) for _, seq, _ in deck.cards]
    widths = [seq[:, 3] * 165.0 for _, seq, _ in deck.cards]
    canvas = Image.new('L', (size, size), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(canvas)
    # Match Aster portrait orthocam framing around Head (center y=162.8, span ~36 cm)
    width_img, height_img = analysis['size']
    ratio = size / max(width_img, height_img)
    offset = (max(width_img, height_img) - np.array([width_img, height_img])) * 0.5
    points = np.array(analysis['points'])
    cx, cy = points[11:23, :2].mean(axis=0) + offset
    # Eye center in Aster bind cm is roughly (0, 159.5); inter-eye normalizer is ~7.0 cm
    px_per_cm = (analysis['normalizer_px'] * ratio) / 7.0
    for pts, ws in zip(pts_all, widths):
        for k in range(len(pts) - 1):
            x0 = cx * ratio + pts[k, 0] * px_per_cm
            y0 = cy * ratio - (pts[k, 1] - 159.5) * px_per_cm
            x1 = cx * ratio + pts[k + 1, 0] * px_per_cm
            y1 = cy * ratio - (pts[k + 1, 1] - 159.5) * px_per_cm
            rad = max(2, int(round(0.55 * float(ws[k]) * px_per_cm)))
            dr.line([(x0, y0), (x1, y1)], fill=255, width=rad)
    return np.asarray(canvas) > 127


def propose_round_candidates(round_idx, base_controls, eval_primary, group_map):
    """Propose up to 3 bounded parameter variants targeting the largest confident region error.

    Round 0: Parting & hairline + global spread
    Round 1: Fringe & crown volume
    Round 2: Left & right sidelocks (width, side_shift, curve)
    Round 3: Length & tip drape / gentle clump polish
    """
    present = set(group_map['summary']['regions'])
    locked = set(group_map.get('locks', ()))
    regs = (eval_primary or {}).get('regions', {})
    candidates = []

    def clone():
        c = deepcopy(base_controls or {'version': 1, 'regions': {}, 'hairline': {'style': 'natural'}, 'smooth': {'strength': 0.25}})
        c.setdefault('version', 1)
        c.setdefault('regions', {})
        return c

    if round_idx == 0:
        # Step 1: Parting & hairline + spread
        part_ref = eval_primary.get('parting_ref') if eval_primary else None
        if part_ref is not None and eval_primary.get('parting_conf', 0) >= 0.35:
            c1 = clone()
            c1['parting'] = round(float(np.clip(part_ref, -0.85, 0.85)), 3)
            c1['hairline'] = {'style': 'natural', 'forehead_height': 0.15}
            candidates.append(('align_parting', c1))
        # Try widening or narrowing lateral spread based on left/right extra vs missing
        l_miss = regs.get('left', {}).get('missing_ratio', 0.0) or 0.0
        l_extra = regs.get('left', {}).get('extra_ratio', 0.0) or 0.0
        r_miss = regs.get('right', {}).get('missing_ratio', 0.0) or 0.0
        r_extra = regs.get('right', {}).get('extra_ratio', 0.0) or 0.0
        net_miss = (l_miss + r_miss) - (l_extra + r_extra)
        if 'sidelock_left' in present or 'sidelock_right' in present:
            c2 = clone()
            sp = 1.12 if net_miss > 0.05 else 0.90
            for r in ('sidelock_left', 'sidelock_right'):
                if r in present and r not in locked:
                    c2['regions'].setdefault(r, {})['spread'] = sp
            candidates.append((f'spread_{sp:.2f}', c2))
        c3 = clone()
        c3['hairline'] = {'style': 'natural', 'forehead_height': 0.20, 'temple_recess': 0.30}
        candidates.append(('hairline_natural', c3))

    elif round_idx == 1:
        # Step 2: Fringe lift/width targeting fringe residual
        if 'fringe' in present and 'fringe' not in locked:
            f_miss = regs.get('fringe', {}).get('missing_ratio', 0.0) or 0.0
            f_extra = regs.get('fringe', {}).get('extra_ratio', 0.0) or 0.0
            for tag, w_val, lift_val in (
                ('fringe_wider', 1.14, -0.25 if f_miss > f_extra else 0.25),
                ('fringe_trim', 0.90, 0.45),
                ('fringe_lower', 1.05, -0.45),
            ):
                c = clone()
                c['regions'].setdefault('fringe', {}).update(width=w_val, lift=lift_val)
                candidates.append((tag, c))

    elif round_idx == 2:
        # Step 3: Sidelocks curve & side_shift independently per side
        for side, reg_key, eval_key, sgn in (
            ('left', 'sidelock_left', 'left', -1.0),
            ('right', 'sidelock_right', 'right', 1.0),
        ):
            if reg_key in present and reg_key not in locked:
                miss = regs.get(eval_key, {}).get('missing_ratio', 0.0) or 0.0
                extra = regs.get(eval_key, {}).get('extra_ratio', 0.0) or 0.0
                c = clone()
                if miss > extra + 0.05:
                    c['regions'].setdefault(reg_key, {}).update(width=1.14, side_shift=round(sgn * 0.75, 2), curve=-0.20)
                    candidates.append((f'{reg_key}_expand', c))
                else:
                    c['regions'].setdefault(reg_key, {}).update(width=0.90, curve=0.45, side_shift=round(-sgn * 0.55, 2))
                    candidates.append((f'{reg_key}_hug', c))
        c_both = clone()
        c_both['clump'] = {'density': 0.62, 'softness': 0.55, 'sidelock_curve': 0.30, 'flyaways': 0.45, 'seed': 1729}
        candidates.append(('clump_hug', c_both))

    else:
        # Step 4: Lower length / back volume polish
        for reg_key in ('back_loose', 'nape', 'tail_center'):
            if reg_key in present and reg_key not in locked:
                lo_miss = regs.get('lower', {}).get('missing_ratio', 0.0) or 0.0
                lo_extra = regs.get('lower', {}).get('extra_ratio', 0.0) or 0.0
                c1 = clone()
                c1['regions'].setdefault(reg_key, {}).update(length=1.10 if lo_miss > lo_extra else 0.92)
                candidates.append((f'{reg_key}_len', c1))
                c2 = clone()
                c2['regions'].setdefault(reg_key, {}).update(spread=1.12 if lo_miss > lo_extra else 0.90)
                candidates.append((f'{reg_key}_spread', c2))
                break

    return candidates[:DEFAULT_BUDGET['variants_per_round']]


def auto_fit_hair(deck, portrait_path, *, proportions=None, locks=None, clean_portrait=None,
                  ignore_mask=None, eval_fn=None, budget=None, seed=1729):
    """Run budgeted, zero-AI-inference iterative hair fitting with strict rollback & review JSON.

    If `eval_fn(controls)` is provided (for full Three.js render evaluation), uses it;
    otherwise uses fast 192px orthographic mask projection screening so unit tests & fast runs work offline.
    """
    t0 = time.monotonic()
    cfg = {**DEFAULT_BUDGET, **(budget or {})}
    gmap = analyze_deck(deck, proportions=proportions, locks=locks)

    if not portrait_path or not Path(portrait_path).is_file():
        return {
            'status': 'needs_review',
            'measurable': False,
            'controls': {'version': 1, 'hairline': {'style': 'natural'}, 'smooth': {'strength': 0.25}},
            'stop_reason': 'no_reference_portrait',
            'ai_calls': 0,
            'renders': 0,
            'elapsed_s': round(time.monotonic() - t0, 3),
            'trials': [],
            'next_action': 'Supply --image for automatic silhouette fitting or edit regions directly.',
        }

    analysis = cached_portrait_analysis(portrait_path)
    if not analysis.get('measurable'):
        return {
            'status': 'needs_review',
            'measurable': False,
            'controls': {'version': 1, 'hairline': {'style': 'natural'}, 'smooth': {'strength': 0.25}},
            'stop_reason': analysis.get('reason', 'unmeasurable_portrait'),
            'ai_calls': 0,
            'renders': 0,
            'elapsed_s': round(time.monotonic() - t0, 3),
            'trials': [],
            'next_action': 'Use a clear front portrait with both eyes visible.',
        }

    # Prepare fast reference mask for cheap inner-loop screening when eval_fn is None
    ref_path = clean_portrait if (clean_portrait and Path(clean_portrait).is_file()) else portrait_path
    rgb_ref, alpha_ref = read_image(Path(ref_path))
    points = np.array(analysis['points'])
    w_img, h_img = analysis['size']
    fast_size = 192
    fast_ratio = fast_size / max(w_img, h_img)
    fast_offset = (max(w_img, h_img) - np.array([w_img, h_img])) * 0.5
    _, _, _, base_mask, _, _, _ = feature_masks(rgb_ref, alpha_ref, points)
    ref_fast = cv2.warpAffine(
        base_mask.astype('uint8'),
        np.array([[fast_ratio, 0, fast_offset[0] * fast_ratio], [0, fast_ratio, fast_offset[1] * fast_ratio]]),
        (fast_size, fast_size),
        flags=cv2.INTER_NEAREST,
    ).astype(bool)
    ign_fast = None
    if ignore_mask is not None:
        ign_fast = project_mask(ignore_mask, w_img, h_img, fast_size)

    renders = 0

    def evaluate_controls(ctrl):
        nonlocal renders
        renders += 1
        if eval_fn is not None:
            result = eval_fn(ctrl)
            if not result.get('gates_measured'):
                result['score'] = {**result['score'], 'feasible': False, 'score': -10.,
                                   'violations': [*result['score']['violations'], 'unverified_render']}
            return result
        d = deck
        if ctrl and ctrl.get('regions'):
            d = apply_region_controls(d, gmap, ctrl['regions'], proportions=proportions)
        if ctrl:
            d = apply_shape_controls(d, gmap, ctrl, proportions=proportions)
        cand_mask = _fast_project_hair_mask(d, size=fast_size, analysis=analysis, proportions=proportions)
        ev = evaluate_masks(ref_fast, cand_mask, analysis=analysis, ratio=fast_ratio, offset=fast_offset, ignore_mask=ign_fast)
        sc = score_candidate(ev, hair_controls=ctrl)
        return {'eval': ev, 'score': sc}

    best_ctrl = {'version': 1, 'regions': {}, 'hairline': {'style': 'natural'}, 'smooth': {'strength': 0.25}}
    base_res = evaluate_controls(None)
    best_res = base_res
    def valid(row):
        return row['feasible'] and row['score'] is not None
    best_score = base_res['score']['score'] if valid(base_res['score']) else -10.0
    best_edit_l2 = 0.0
    best_valid_ctrl = None
    trials = [{
        'round': -1,
        'label': 'baseline_source',
        'feasible': valid(base_res['score']) if eval_fn else None,
        'score': best_score,
        'iou': base_res['eval'].get('iou'),
        'chamfer_head_w': base_res['eval'].get('chamfer_head_w'),
        'accepted': bool(eval_fn) and valid(base_res['score']),
        'violations': base_res['score']['violations'],
    }]

    no_improve = 0
    stop_reason = 'budget_reached'
    for r in range(min(DEFAULT_BUDGET['max_rounds'],cfg['max_rounds'])):
        props = propose_round_candidates(r, best_valid_ctrl or best_ctrl, best_res['eval'], gmap)
        if r == 0 and not locks and 'fringe' in gmap['summary']['regions'] and any(
                v.startswith(('eye_warning_', 'pupil_occluded_')) for v in base_res['score']['violations']):
            props = [(f'open_fringe_{i}', {'version': 1, 'regions': {'fringe': {
                'lift': lift, 'width': width}}, 'cut_clearance': clearance})
                for i, (lift,width,clearance) in enumerate(((0.6,0.94,0.6),(1.2,0.86,1.5),(1.8,0.78,2.4)))]
        if any(v.startswith(('eye_warning_', 'pupil_occluded_')) for v in base_res['score']['violations']) and valid(best_res['score']):
            stop_reason = 'eye_clearance_recovered'
            break
        props = props[:min(DEFAULT_BUDGET['variants_per_round'],cfg['variants_per_round'])]
        if not props:
            stop_reason = 'no_eligible_edits'
            break
        improved = False
        round_best = None
        for label, cand_ctrl in props:
            res = evaluate_controls(cand_ctrl)
            sc = res['score']
            cand_score = sc['score'] if sc['feasible'] and sc['score'] is not None else -10.0
            cand_l2 = sc['edit_l2']
            # Tie-break prefers fewer edits (smaller edit_l2)
            better = valid(sc) and (
                (cand_score > best_score + cfg['min_improvement'])
                or (abs(cand_score - best_score) <= 1e-4 and cand_l2 < best_edit_l2 - 1e-4)
            )
            trials.append({
                'round': r,
                'label': label,
                'feasible': valid(sc) if eval_fn else None,
                'violations': sc['violations'],
                'score': cand_score,
                'iou': res['eval'].get('iou'),
                'chamfer_head_w': res['eval'].get('chamfer_head_w'),
                'edit_l2': cand_l2,
                'accepted': False,
            })
            if better and (round_best is None or cand_score > round_best[0]):
                round_best = (cand_score, cand_l2, cand_ctrl, res, len(trials) - 1)
        if round_best is not None:
            best_score, best_edit_l2, best_valid_ctrl, best_res, t_idx = round_best
            trials[t_idx]['accepted'] = bool(eval_fn)
            improved = True
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= cfg['patience']:
                stop_reason = f'no_improvement_{cfg["patience"]}_rounds'
                break

    verified = eval_fn is not None and valid(best_res['score'])
    status = ('screening_only' if eval_fn is None else 'verified' if verified else 'needs_review')
    # Build concise agent-facing review payload
    ev = best_res['eval']
    reg_summary = {
        k: {'iou': v.get('iou'), 'boundary_err': v.get('boundary_err'), 'conf': v.get('confidence')}
        for k, v in (ev.get('regions') or {}).items() if v.get('visible')
    }
    worst_reg = min(
        ((k, v['iou']) for k, v in reg_summary.items() if v['iou'] is not None),
        key=lambda kv: kv[1],
        default=(None, None),
    )
    next_act = (
        f'Inspect region {worst_reg[0]} (IoU={worst_reg[1]}) or approve.'
        if worst_reg[0] and worst_reg[1] < 0.72 else 'Ready for visual art review.'
    )

    if not verified:
        next_act = 'Render and verify eyes, mesh, collisions and locks.' if eval_fn is None else 'Manual correction required. No valid render.'
    return {
        'status': status,
        'version': FIT_VERSION,
        'measurable': True,
        'cards_sha256': deck.origin['cards_sha256'],
        'seed': seed,
        'weights': FIT_WEIGHTS,
        'baseline': {
            'score': base_res['score']['score'],
            'iou': base_res['eval'].get('iou'),
            'chamfer_head_w': base_res['eval'].get('chamfer_head_w'),
        },
        'selected': {
            'score': best_score,
            'iou': ev.get('iou'),
            'chamfer_head_w': ev.get('chamfer_head_w'),
            'hd95_head_w': ev.get('hd95_head_w'),
            'parting_err': ev.get('parting_err'),
            'edit_l2': best_edit_l2,
        },
        'controls': best_valid_ctrl,
        'region_metrics': reg_summary,
        'warnings': best_res['score']['violations'] or ([] if verified else [status]),
        'trials': trials,
        'stop_reason': stop_reason,
        'next_action': next_act,
        'ai_calls': 0,
        'renders': renders,
        'elapsed_s': round(time.monotonic() - t0, 3),
    }


def write_hair_review(folder, deck, *, fit_report=None, visibility=None, eval_summary=None):
    """Write concise 4-angle 960x240 hair-review.png and structured hair-review.json."""
    folder = Path(folder)
    shots = ('face0', 'face35', 'hair90', 'hair180')
    if all((folder / f'{s}.png').is_file() for s in shots):
        img = Image.new('RGB', (4 * 240, 240), (25, 35, 56))
        for i, s in enumerate(shots):
            with Image.open(folder / f'{s}.png') as im:
                img.paste(im.convert('RGB').resize((240, 240), Image.Resampling.LANCZOS), (240 * i, 0))
        img.save(folder / 'hair-review.png', format='PNG')
    payload = {
        'version': FIT_VERSION,
        'id': folder.parent.name,
        'cards': deck.origin['count'],
        'cards_sha256': deck.origin['cards_sha256'],
        'seed': deck.origin.get('seed'),
        'region_metrics': (fit_report or {}).get('region_metrics') or (eval_summary or {}).get('hair_regions', {}),
        'iou': (fit_report or {}).get('selected', {}).get('iou') or (eval_summary or {}).get('hair_mask_iou'),
        'chamfer_head_w': (fit_report or {}).get('selected', {}).get('chamfer_head_w'),
        'near_pupil_pct': {k: v.get('near_pupil_pct') for k, v in (visibility or {}).items()},
        'warnings': list((fit_report or {}).get('warnings', [])) + [
            f'eye_{k}' for k, v in (visibility or {}).items() if v.get('warning')
        ],
        'trials_tried': len((fit_report or {}).get('trials', [])),
        'stop_reason': (fit_report or {}).get('stop_reason', 'single_pass'),
        'next_action': (fit_report or {}).get('next_action', 'Review hair-review.png'),
        'ai_calls': (fit_report or {}).get('ai_calls', 0),
        'image': 'hair-review.png',
        'art': 'pending',
    }
    save_json(folder / 'hair-review.json', payload)
    return payload
