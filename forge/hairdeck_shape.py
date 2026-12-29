"""Parametric skull-conforming hairline, leader-driven clump deformation, and curve fairing.

Used opt-in via hair_controls (v1) after hairdeck_groups classification and before
hairdeck_mesh meshing. Never mutates legacy cards.json or changes non-hair geometry.
"""
from copy import deepcopy
import math

import numpy as np

from hairdeck_groups import (
    CENTER,
    REGIONS,
    deck_card_ids,
    from_head_cm,
    head_scale_vector,
    to_head_cm,
    validate_group_map,
)
from hairdeck_mesh import SCALE
from hairdeck_source import Deck
from portrait import SK
from shape import smooth

HAIRLINE_STYLES = ('natural', 'soft_arch', 'swept')


def hairline_y(azimuth, *, parting_norm=0.0, forehead_height=0.0, temple_recess=0.35, style='natural'):
    """Compute smooth skull-conforming hairline Y (cm) around head azimuth a in [-pi, pi].

    a = 0 is forehead center (+Z), +pi/2 is viewer-right (+X), -pi/2 is viewer-left (-X), +-pi is nape (-Z).
    Rises smoothly around the actual parting azimuth so the scalp cap tucks cleanly behind
    the parting cards without forming a flat horizontal bar or a sharp artificial V-notch.
    """
    a = np.asarray(azimuth, dtype=float)
    front = np.cos(a)
    part_norm = float(np.clip(parting_norm, -0.85, 0.85))
    fh = float(np.clip(forehead_height, -1.0, 1.0))
    recess = float(np.clip(temple_recess, 0.0, 1.0))
    a_part = math.asin(part_norm)

    # Base cranial transition from nape (154.5 cm) -> behind ears -> forehead (~167.0 cm)
    base = 154.5 + 6.1 * smooth((front + 0.66) / 0.62) + 5.65 * smooth((front - 0.03) / 0.73)
    front_mask = smooth((front - 0.12) / 0.52)

    # Temple slight upward curve at |a| ~ 0.65..1.05 rad (safe from eyes and ears)
    temple = (np.exp(-((a - 0.82) / 0.34) ** 2) + np.exp(-((a + 0.82) / 0.34) ** 2)) * front_mask
    # Organic parting arch: lifts scalp cap subtly into the parting so no flat dark bar shows below roots
    da_part = np.arctan2(np.sin(a - a_part), np.cos(a - a_part))
    part_lift = np.exp(-((da_part / 0.42) ** 2)) * front_mask

    if style == 'swept':
        arch = (1.65 + 0.85 * fh) * front_mask + 0.70 * recess * temple + 0.75 * part_lift
    elif style == 'soft_arch':
        arch = (0.95 + 0.75 * fh) * front_mask + 0.40 * recess * temple + 0.55 * part_lift
    else:  # 'natural'
        # Subtle organic micro-wave breaks ruler-straight silhouette without sawtooth teeth
        organic = (0.14 * np.cos(3.0 * (a - a_part)) + 0.07 * np.cos(7.0 * a)) * front_mask
        arch = (0.95 + 0.75 * fh) * front_mask + 0.45 * recess * temple + 1.35 * part_lift + organic

    y = base + arch
    # Guard forehead lower bound strictly above brows/eyes (>= 164.6 cm in front) and below crown top (<= 172.0 cm)
    forehead_floor = 164.6 * front_mask + 154.0 * (1.0 - front_mask)
    return np.clip(y, forehead_floor, 172.0)


def skull_point_at(azimuth, y_cm):
    """Project (azimuth, y_cm) onto Aster's cranial ellipsoid SK(y) with gentle hair-root lift."""
    w, f, b = np.moveaxis(SK(y_cm), -1, 0)
    lift = 0.24 + 0.23 * smooth((y_cm - 161.0) / 5.0)
    x = (w + lift) * np.sin(azimuth)
    z = 0.5 * (f + b) + (0.5 * (f - b) + lift) * np.cos(azimuth)
    return np.stack([x, y_cm, z], axis=-1)


def fair_curve_cm(pts_cm, widths_raw, heights_raw, *, strength=0.35, tie_index=None, max_curv_ratio=0.72):
    """Arc-length curve fairing preserving root, tip position/direction, tie point, and curls.

    Also deduplicates near-zero segments and enforces minimum ribbon thickness ratio so
    thin tapered tips never invert normals.
    """
    pts = np.asarray(pts_cm, dtype=float).copy()
    w = np.asarray(widths_raw, dtype=float).copy()
    h = np.asarray(heights_raw, dtype=float).copy()
    n = len(pts)
    if n < 3:
        return pts, w, h

    # 1. Deduplicate near-collapsed points (keeping endpoints intact)
    keep = [0]
    for i in range(1, n - 1):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) >= 0.05:
            keep.append(i)
    if np.linalg.norm(pts[-1] - pts[keep[-1]]) < 0.05 and len(keep) > 2:
        keep[-1] = n - 1
    else:
        keep.append(n - 1)
    if len(keep) >= 3 and len(keep) < n:
        pts = pts[keep]
        w = w[keep]
        h = h[keep]
        n = len(pts)

    # 2. Curvature-aware Taubin-like fairing (smooths kinks without shrinking curls or flattening waves)
    s_amt = float(np.clip(strength, 0.0, 1.0))
    if s_amt > 1e-4 and n >= 5:
        root_p = pts[0].copy()
        tip_p = pts[-1].copy()
        tip_dir = tip_p - pts[-2]
        tip_len = float(np.linalg.norm(tip_dir))
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        seg_u = np.diff(pts, axis=0) / np.maximum(seg[:, None], 1e-8)
        # Measure interior turning angles: preserve intentional gentle curls, smooth sharp jagged spikes
        cos_turn = np.einsum('ij,ij->i', seg_u[:-1], seg_u[1:]).clip(-1.0, 1.0)
        angles = np.arccos(cos_turn)  # len n-2

        for _ in range(2):
            prev = pts.copy()
            # Arc-length weighted neighbor average
            d_prev = np.maximum(np.linalg.norm(prev[1:-1] - prev[:-2], axis=1), 1e-5)
            d_next = np.maximum(np.linalg.norm(prev[2:] - prev[1:-1], axis=1), 1e-5)
            wt_prev = d_next / (d_prev + d_next)
            wt_next = d_prev / (d_prev + d_next)
            avg = wt_prev[:, None] * prev[:-2] + wt_next[:, None] * prev[2:]
            # Adapt smoothing weight: low on smooth curls (< 25 deg), stronger on kinks (> 35 deg)
            adapt = s_amt * (0.25 + 0.55 * smooth((angles - 0.35) / 0.55))
            # Pin endpoints, near-tip direction anchor, and optional tie knot index
            adapt[0] *= 0.25
            adapt[-1] *= 0.25
            if tie_index is not None and 0 < tie_index < n - 1:
                adapt[tie_index - 1] = 0.0
            pts[1:-1] = prev[1:-1] + adapt[:, None] * (avg - prev[1:-1])
            pts[0] = root_p
            pts[-1] = tip_p
            # Restore tip approach direction gently so tip silhouettes stay crisp
            if tip_len > 1e-5:
                cur_dir = pts[-1] - pts[-2]
                cur_len = float(np.linalg.norm(cur_dir))
                if cur_len > 1e-5:
                    blended = 0.65 * (tip_dir / tip_len) + 0.35 * (cur_dir / cur_len)
                    blended /= max(float(np.linalg.norm(blended)), 1e-8)
                    pts[-2] = pts[-1] - blended * cur_len

    # 3. Curvature-vs-radius width guard + needle-tip minimum thickness guard
    seg = np.diff(pts, axis=0)
    ds = np.linalg.norm(seg, axis=1)
    if len(ds) >= 2:
        seg_u = seg / np.maximum(ds[:, None], 1e-8)
        turn = np.arccos(np.einsum('ij,ij->i', seg_u[:-1], seg_u[1:]).clip(-1.0, 1.0))
        local_ds = np.minimum(ds[:-1], ds[1:])
        # Radius of curvature R ~ ds / turn; cap half-width in cm to max_curv_ratio * R
        mean_scale = float(np.mean(SCALE[[0, 2]]))
        r_curv = np.where(turn > 0.22, local_ds / np.maximum(turn, 1e-4), 1e6)
        max_w_raw = (2.0 * max_curv_ratio * r_curv) / mean_scale
        w[1:-1] = np.minimum(w[1:-1], np.maximum(max_w_raw, 0.0004))

    # Avoid razor-flat needle ribbons where top/bottom edges invert vertex normals
    w = np.clip(w, 0.00022, 0.34)
    h = np.clip(np.maximum(h, 0.18 * w), 0.00014, 0.34)
    return pts, w, h


def apply_shape_controls(deck, group_map, hair_controls, *, proportions=None):
    """Apply Phase 3 parametric hairline alignment, clump deformation, and curve fairing.

    Strictly operates from the immutable source deck (never compounds), respects region locks
    and 'unknown' cards, protects eye clearance, and falls back per-card if bounds fail.
    """
    if not hair_controls:
        return deck
    validate_group_map(group_map, deck)

    parting = hair_controls.get('parting')
    if parting is None:
        parting = group_map.get('parting_norm', 0.0)
    parting = float(np.clip(parting, -1.0, 1.0))
    parting_x_cm = parting * 8.35

    hl_cfg = hair_controls.get('hairline') or {}
    hl_enabled = bool(hl_cfg) or (hair_controls.get('parting') is not None)
    hl_style = hl_cfg.get('style', 'natural') if isinstance(hl_cfg, dict) else (hl_cfg if hl_cfg in HAIRLINE_STYLES else 'natural')
    if hl_style not in HAIRLINE_STYLES:
        raise ValueError(f'Unknown hairline style: {hl_style!r}')
    fh_height = float(hl_cfg.get('forehead_height', 0.0)) if isinstance(hl_cfg, dict) else 0.0
    temple_recess = float(hl_cfg.get('temple_recess', 0.35)) if isinstance(hl_cfg, dict) else 0.35
    root_follow = float(hl_cfg.get('root_follow', 0.55)) if isinstance(hl_cfg, dict) else 0.55

    clump_cfg = hair_controls.get('clump') or {}
    clump_density = float(np.clip(clump_cfg.get('density', 0.5), 0.0, 1.0)) if clump_cfg else 0.5
    softness = float(np.clip(clump_cfg.get('softness', 0.5), 0.0, 1.0)) if clump_cfg else 0.5
    sidelock_curve = float(np.clip(clump_cfg.get('sidelock_curve', 0.0), -1.0, 1.0)) if clump_cfg else 0.0
    flyaways = float(np.clip(clump_cfg.get('flyaways', 0.5), 0.0, 1.0)) if clump_cfg else 0.5
    clump_seed = int(clump_cfg.get('seed', 1729)) if clump_cfg else 1729
    has_clump = bool(clump_cfg)

    smooth_cfg = hair_controls.get('smooth')
    if smooth_cfg is True:
        smooth_strength = 0.35
    elif isinstance(smooth_cfg, dict):
        smooth_strength = float(np.clip(smooth_cfg.get('strength', 0.35), 0.0, 1.0))
    elif isinstance(smooth_cfg, (int, float)):
        smooth_strength = float(np.clip(smooth_cfg, 0.0, 1.0))
    else:
        smooth_strength = 0.0

    if not (hl_enabled or has_clump or smooth_strength > 0.0):
        return deck

    ids = deck_card_ids(deck)
    by_id = {c['id']: c for c in group_map['cards']}
    locked_regions = set(group_map.get('locks', ()))
    tie_centers = [np.array(t['center_cm'], dtype=float) for t in group_map.get('tie_points', [])]

    # Precompute head-cm curves for all cards
    pts_map = {}
    for cid, (_, seq, _) in zip(ids, deck.cards):
        pts_map[cid] = to_head_cm(seq[:, :3], proportions=proportions)

    # First pass: compute leader target displacements per clump
    leader_deltas = {}
    rng = np.random.default_rng(clump_seed)
    # Deterministic per-card variation keyed by sorted card_id so shuffling input never changes RNG draw!
    card_noise = {}
    for cid in sorted(ids):
        card_noise[cid] = rng.uniform(-1.0, 1.0, size=4)

    def _compute_card_delta(cid, pts_cm, entry):
        n = len(pts_cm)
        seg = np.linalg.norm(np.diff(pts_cm, axis=0), axis=1)
        arc = np.r_[0.0, np.cumsum(seg)]
        s = arc / max(float(arc[-1]), 1e-8)
        delta = np.zeros_like(pts_cm)
        reg = entry['region']

        # 1. Hairline root alignment (only affects frontal/crown/sidelock roots near forehead, decays rapidly along s)
        if hl_enabled and reg in ('fringe', 'crown', 'sidelock_left', 'sidelock_right'):
            root = pts_cm[0]
            az = math.atan2(root[0], root[2] - CENTER[2])
            if math.cos(az) > 0.15 and root[1] >= 162.0:
                target_y = float(hairline_y(
                    az, parting_norm=parting, forehead_height=fh_height,
                    temple_recess=temple_recess, style=hl_style,
                ))
                # Pull root smoothly toward hairline surface height (bounded to +-1.8 cm so fringe never drops into eyes)
                dy_root = float(np.clip((target_y - root[1]) * root_follow, -1.6, 1.8))
                # Subtle part-parting divergence at root so hair visibly grows away from parting_x_cm
                dx_part = 0.0
                if reg == 'fringe' and abs(root[0] - parting_x_cm) < 3.0:
                    side_sign = -1.0 if (pts_cm[-1, 0] < parting_x_cm) else 1.0
                    dx_part = side_sign * 0.45 * (1.0 - abs(root[0] - parting_x_cm) / 3.0)
                decay = np.exp(-((s / 0.30) ** 2))
                delta[:, 1] += dy_root * decay
                delta[:, 0] += dx_part * decay

        # 2. Clump leader shaping (sidelock cheek hug + softness organic sway)
        if has_clump:
            ramp = s * s * (3.0 - 2.0 * s)
            if reg in ('sidelock_left', 'sidelock_right') and abs(sidelock_curve) > 1e-4:
                side = -1.0 if reg == 'sidelock_left' else 1.0
                # Hug inward along X toward cheek and gently tuck protruding +Z tips back toward jaw
                delta[:, 0] -= side * sidelock_curve * 1.9 * (s ** 1.6)
                z_excess = np.maximum(0.0, pts_cm[:, 2] - 8.2)
                delta[:, 2] -= sidelock_curve * (0.65 * z_excess * ramp + 0.55 * np.sin(np.pi * s) * s)
            # Softness adds gentle organic wave & separation without straightening curls
            if softness != 0.5:
                n_vec = card_noise[cid]
                amp = (softness - 0.5) * 0.85
                delta[:, 0] += amp * n_vec[0] * np.sin(np.pi * s) * s
                delta[:, 2] += amp * 0.6 * n_vec[1] * np.sin(np.pi * s) * s
        return delta

    # Compute leader displacements first
    for cid, entry in by_id.items():
        if entry['role'] == 'leader' and not entry.get('locked') and entry['region'] not in locked_regions and entry['region'] != 'unknown':
            leader_deltas[cid] = _compute_card_delta(cid, pts_map[cid], entry)

    new_cards = []
    for cid, (kind, seq, colors) in zip(ids, deck.cards):
        entry = by_id[cid]
        reg = entry['region']
        if reg == 'unknown' or entry.get('locked') or reg in locked_regions:
            new_cards.append((kind, seq.copy(), None if colors is None else colors.copy()))
            continue

        pts_orig = pts_map[cid]
        w_orig = seq[:, 3].copy()
        h_orig = seq[:, 4].copy()

        # Interpolate leader displacement onto followers/flyaways by root proximity + own hairline offset
        if entry['role'] == 'leader':
            delta = leader_deltas.get(cid, np.zeros_like(pts_orig))
        else:
            pid = entry['parent_id']
            own_delta = _compute_card_delta(cid, pts_orig, entry)
            if pid and pid in leader_deltas:
                p_pts = pts_map[pid]
                p_delta = leader_deltas[pid]
                d_root = float(np.linalg.norm(pts_orig[0] - p_pts[0]))
                # Resample leader delta onto this follower's arc parameter
                s_src = np.linspace(0.0, 1.0, len(p_delta))
                s_dst = np.linspace(0.0, 1.0, len(pts_orig))
                interp_delta = np.column_stack([np.interp(s_dst, s_src, p_delta[:, d]) for d in range(3)])
                wt = math.exp(-((d_root / 4.2) ** 2))
                # Clump density draws followers slightly closer toward their leader centerline
                pull = np.zeros_like(pts_orig)
                if has_clump and clump_density != 0.5:
                    p_res = np.column_stack([np.interp(s_dst, s_src, p_pts[:, d]) for d in range(3)])
                    pull = (p_res - pts_orig) * ((clump_density - 0.5) * 0.36 * (s_dst ** 1.2)[:, None])
                delta = wt * interp_delta + (1.0 - wt) * own_delta + pull
            else:
                delta = own_delta

        # Eye-zone safety guard: prevent frontal fringe tips from dropping lower into the pupil zone
        if reg == 'fringe':
            in_eye_x = np.abs(pts_orig[:, 0]) < 5.5
            below_brow = (pts_orig[:, 1] + delta[:, 1]) < np.minimum(pts_orig[:, 1], 160.2)
            delta[:, 1] = np.where(in_eye_x & below_brow, np.maximum(delta[:, 1], 0.0), delta[:, 1])

        # Find nearest tie knot index on this card so fairing pins the hair tie
        tie_idx = None
        if tie_centers and reg in ('tail_center', 'tail_left', 'tail_right', 'bun'):
            best_d = 4.5
            for tc in tie_centers:
                dists = np.linalg.norm(pts_orig - tc, axis=1)
                mi = int(np.argmin(dists))
                if dists[mi] < best_d:
                    best_d = float(dists[mi])
                    tie_idx = mi

        # Scale width/flyaways deterministically without spawning unbudgeted cards
        w_new = w_orig.copy()
        h_new = h_orig.copy()
        if has_clump:
            n_vec = card_noise[cid]
            # Seeded subtle natural width variation (+-8% scaled by softness)
            w_var = 1.0 + 0.08 * softness * n_vec[2]
            if entry['role'] == 'flyaway':
                # flyaways in [0, 1] adjusts existing thin/flyaway card width (0.5 = source, 0 = tucked thin, 1 = airy)
                w_var *= 0.65 + 0.70 * flyaways
            w_new = np.clip(w_new * w_var, 0.00022, 0.34)
            h_new = np.clip(h_new * math.sqrt(max(w_var, 0.35)), 0.00014, 0.34)

        # Apply with automatic rollback / half-step guard if geometry exceeds safe limits
        applied_seq = seq.copy()
        for scale_try in (1.0, 0.5, 0.0):
            cand_pts = pts_orig + delta * scale_try
            if smooth_strength > 0.0 and scale_try > 0.0:
                cand_pts, cand_w, cand_h = fair_curve_cm(
                    cand_pts, w_new, h_new,
                    strength=smooth_strength * scale_try,
                    tie_index=tie_idx,
                )
            else:
                cand_w = w_new if scale_try > 0.0 else w_orig
                cand_h = h_new if scale_try > 0.0 else h_orig
            raw_pts = from_head_cm(cand_pts, proportions=proportions)
            if (np.isfinite(raw_pts).all() and not np.any(np.abs(raw_pts) > 1.95)
                    and len(raw_pts) >= 3 and np.linalg.norm(np.ptp(raw_pts, axis=0)) > 1e-6):
                # Re-pack sequence (resampling root orientation columns 5:8 if deduplication changed row count)
                if len(raw_pts) != len(seq):
                    s_old = np.linspace(0.0, 1.0, len(seq))
                    s_new = np.linspace(0.0, 1.0, len(raw_pts))
                    orient = np.column_stack([np.interp(s_new, s_old, seq[:, d]) for d in range(5, 8)])
                else:
                    orient = seq[:, 5:8].copy()
                applied_seq = np.column_stack([raw_pts, cand_w, cand_h, orient])
                break

        new_cards.append((kind, applied_seq, None if colors is None else colors.copy()))

    origin = dict(deck.origin)
    origin['card_ids'] = ids
    return Deck(new_cards, deck.raw, origin)
