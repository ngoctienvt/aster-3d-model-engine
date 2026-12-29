"""Head-normalized hair region classification, clump hierarchy, and absolute controls.

Pipeline: hairdeck_source.read_cards -> normalize to Aster head cm -> classify regions &
clumps (order-invariant, content-hashed IDs) -> absolute non-compounding transforms ->
hairdeck_mesh.make.

Never mutates legacy HairDeck JSON on disk. All sidecar annotations are versioned and
bound to the immutable source cards_sha256.
"""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np

from hairdeck_mesh import CENTER, PROXY, SCALE, unit
from hairdeck_source import Deck

GROUPS_VERSION = 1

REGIONS = (
    'fringe',
    'sidelock_left',
    'sidelock_right',
    'crown',
    'nape',
    'back_loose',
    'bun',
    'tail_center',
    'tail_left',
    'tail_right',
    'unknown',
)

ROLES = ('leader', 'follower', 'flyaway')

# High-contrast diagnostic RGB colors (0..1) per region for visual verification renders.
REGION_COLORS = {
    'fringe': (0.98, 0.84, 0.16),         # bright yellow
    'sidelock_left': (0.14, 0.86, 0.96),  # cyan (viewer left, x < 0)
    'sidelock_right': (0.96, 0.24, 0.78), # magenta (viewer right, x > 0)
    'crown': (0.24, 0.46, 0.98),          # royal blue
    'nape': (0.22, 0.84, 0.36),           # emerald green
    'back_loose': (0.62, 0.32, 0.96),     # violet
    'bun': (0.98, 0.56, 0.14),            # amber/gold
    'tail_center': (0.96, 0.28, 0.18),    # vermilion red
    'tail_left': (0.16, 0.62, 0.54),      # teal
    'tail_right': (0.68, 0.94, 0.18),     # lime
    'unknown': (0.58, 0.58, 0.62),        # neutral gray
}

# Canonical Aster adult head landmarks in bind centimetres (matches hairdeck_mesh.CENTER).
HEAD_LANDMARKS_CM = {
    'center': CENTER.tolist(),
    'forehead': [0.0, 167.2, 9.6],
    'crown': [0.0, 173.3, -0.35],
    'ear_left': [-8.35, 159.8, -0.2],
    'ear_right': [8.35, 159.8, -0.2],
    'nape': [0.0, 154.5, -9.8],
    'radii': [8.35, 10.75, 10.25],
}

CONTROL_LIMITS = {
    'width': (0.55, 1.45),
    'length': (0.50, 1.50),
    'spread': (0.50, 1.70),
    'lift': (-3.0, 3.0),        # cm vertical shift (positive = up)
    'forward': (-3.5, 3.5),     # cm Z shift (positive = forward)
    'side_shift': (-3.5, 3.5),  # cm X shift (viewer-right positive)
    'curve': (-1.0, 1.0),       # lateral inward/outward curl factor
    'tip_taper': (0.50, 1.50),
}


def head_scale_vector(proportions=None):
    """Compute head normalization scale factors from Aster proportions (Cranium/FaceLength)."""
    if not proportions:
        return np.ones(3, dtype=float)
    cranium = float(proportions.get('Cranium', 0.0))
    face_len = float(proportions.get('FaceLength', 0.0))
    # Approximate Cranium scaling around head center so region thresholds stay invariant across head sizes.
    s_uni = float(np.clip(1.0 + 0.14 * cranium, 0.82, 1.22))
    s_y = float(np.clip(s_uni * (1.0 + 0.04 * face_len), 0.80, 1.25))
    return np.array([s_uni, s_y, s_uni], dtype=float)


def to_head_cm(points_raw, *, proportions=None):
    """Convert raw HairDeck head-frame points into canonical Aster head bind space (cm).

    Convention: +X = viewer right (character left), -X = viewer left (character right),
    +Y = up, +Z = forward (facing camera). Never call twice on already-fitted points.
    """
    pts = np.asarray(points_raw, dtype=float)
    xyz = (pts - PROXY) * SCALE + CENTER
    if proportions:
        inv_s = 1.0 / head_scale_vector(proportions)
        xyz = (xyz - CENTER) * inv_s + CENTER
    return xyz


def from_head_cm(points_cm, *, proportions=None):
    """Exact inverse of to_head_cm back into HairDeck raw head-frame coordinates."""
    xyz = np.asarray(points_cm, dtype=float)
    if proportions:
        s = head_scale_vector(proportions)
        xyz = (xyz - CENTER) * s + CENTER
    return (xyz - CENTER) / SCALE + PROXY


def stable_card_ids(cards):
    """Generate order-invariant, content-addressed IDs for every card in a Deck."""
    base_hashes = []
    full_digests = []
    for shape, seq, _ in cards:
        arr = np.asarray(seq, dtype=float)
        # Quantize to 0.1 mm in raw space so floating formatting jitter doesn't alter IDs.
        q = np.round(arr[:, :5], 4)
        payload = f'{shape}:{len(arr)}:'.encode() + q.tobytes()
        h = sha256(payload).hexdigest()
        base_hashes.append(h[:12])
        full_digests.append(h)

    # Resolve exact geometric duplicates deterministically regardless of input ordering.
    counts = {}
    for h in base_hashes:
        counts[h] = counts.get(h, 0) + 1
    out = [None] * len(cards)
    grouped = {}
    for idx, h in enumerate(base_hashes):
        grouped.setdefault(h, []).append(idx)
    for h, idxs in grouped.items():
        if len(idxs) == 1:
            out[idxs[0]] = f'c_{h}'
        else:
            # Deterministic tie-break using full digest (and color bytes if present)
            ordered = sorted(idxs, key=lambda i: (full_digests[i], sha256(
                np.round(cards[i][2], 4).tobytes()).hexdigest() if cards[i][2] is not None else ''))
            for rank_i, orig_idx in enumerate(ordered, 1):
                out[orig_idx] = f'c_{h}_{rank_i}'
    return out


def _resample_curve(pts, n=9):
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    arc = np.r_[0.0, np.cumsum(seg)]
    total = float(arc[-1])
    if total < 1e-8:
        return np.repeat(pts[:1], n, axis=0), 0.0
    s = np.linspace(0.0, total, n)
    out = np.column_stack([np.interp(s, arc, pts[:, d]) for d in range(3)])
    return out, total


def _card_features(seq, *, proportions=None):
    pts_cm = to_head_cm(seq[:, :3], proportions=proportions)
    res, arc_len = _resample_curve(pts_cm, 9)
    root = pts_cm[0]
    mid = res[4]
    tip = pts_cm[-1]
    chord = tip - root
    chord_len = float(np.linalg.norm(chord))
    chord_dir = chord / max(chord_len, 1e-6)
    # Approximate cross-section width in cm (using mean of SCALE X/Z)
    width_cm = float(np.mean(seq[:, 3]) * np.mean(SCALE[[0, 2]]))
    # Radial prominence from head center for leader selection
    rel = res - CENTER
    radii = np.linalg.norm(rel / np.array([8.35, 10.75, 10.25]), axis=1)
    prominence = float(np.percentile(radii, 85))
    return {
        'pts_cm': pts_cm,
        'resampled': res,
        'root': root,
        'mid': mid,
        'tip': tip,
        'arc_len': arc_len,
        'chord_len': chord_len,
        'chord_dir': chord_dir,
        'width_cm': width_cm,
        'prominence': prominence,
        'y_min': float(pts_cm[:, 1].min()),
        'y_max': float(pts_cm[:, 1].max()),
        'z_max': float(pts_cm[:, 2].max()),
        'z_min': float(pts_cm[:, 2].min()),
        'x_mean': float(res[:, 0].mean()),
        'z_mean': float(res[:, 2].mean()),
    }


def _detect_parting_x(feats):
    """Estimate normalized & cm parting X from upper frontal/crown card roots & flow."""
    # Look at cards rooted near top/front forehead that diverge left vs right.
    left_roots = []
    right_roots = []
    for f in feats:
        rx, ry, rz = f['root']
        tx = f['tip'][0]
        if ry >= 164.5 and rz >= -4.5 and abs(rx) <= 7.5:
            dx = tx - rx
            if dx < -0.8:
                left_roots.append((rx, max(0.2, abs(dx))))
            elif dx > 0.8:
                right_roots.append((rx, max(0.2, abs(dx))))
    if not left_roots or not right_roots:
        return 0.0
    # Parting lies near the boundary between rightward-sweeping roots and leftward-sweeping roots.
    lx = float(np.average([x for x, _ in left_roots], weights=[w for _, w in left_roots]))
    rx = float(np.average([x for x, _ in right_roots], weights=[w for _, w in right_roots]))
    part = float(np.clip(0.5 * (lx + rx), -5.5, 5.5))
    return round(part, 3)


def _detect_tie_points(feats, ids):
    """Detect 0, 1 (central ponytail/bun), or 2 (left/right twintails) gather points.

    Order-invariant and strictly grounded in 3D tie geometry:
    - Elevated/protruding tie crest: multiple long cards protrude distinctly off the skull
      ellipsoid (ellip_r >= 1.42) while above y >= 158 cm (high ponytail / high twintails), OR
    - True convergence pinch: roots are substantially wider than the gather waist
      (root_spread >= 1.65 * hub_spread, hub_spread <= 2.6 cm) for low ties.
    Never hallucinates tails on short bobs or untied loose sheets draping flush over the skull.
    """
    RADII = np.array([8.35, 10.75, 10.25], dtype=float)
    candidates = [
        idx for idx, f in enumerate(feats)
        if f['arc_len'] >= 18.0 and f['y_min'] < 150.0 and f['z_mean'] < 2.5
    ]
    if len(candidates) < 5:
        return []
    candidates.sort(key=lambda idx: ids[idx])

    # Paired high loops return to the crown. Require both a curved wrap and
    # independent descending strands per side, so loose sheets cannot form ties.
    loops = []
    for sign in (-1, 1):
        wraps = []
        for i in sorted(range(len(feats)), key=lambda j: ids[j]):
            f = feats[i]
            pts = f['resampled']
            lateral = sign * pts[:, 0]
            if (f['y_min'] > CENTER[1] and lateral.max() > 1.35 * RADII[0]
                    and lateral.max() - max(lateral[0], lateral[-1]) > 2.
                    and f['arc_len'] > 1.6 * np.linalg.norm(pts[0]-pts[-1])):
                wraps.append(i)
        if not wraps:
            continue
        hub = np.mean([feats[i]['resampled'].mean(axis=0) for i in wraps], axis=0)
        members = {i for i in candidates if np.linalg.norm(
            feats[i]['resampled'] - hub, axis=1).min() < 5.0}
        if len(members) >= 2 and sign * hub[0] > 0.65 * RADII[0]:
            loops.append(dict(kind='tail_left' if sign < 0 else 'tail_right',
                              center_cm=np.round(hub,2).tolist(), member_count=len(members),
                              members=members, wraps=set(wraps)))
    if len(loops) == 2 and not loops[0]['members'].intersection(loops[1]['members']):
        return loops

    gather_pts = []
    gather_owner = []
    gather_er = []
    for idx in candidates:
        res = feats[idx]['resampled']
        for k in (1, 2, 3, 4):
            p = res[k]
            er = float(np.linalg.norm((p - CENTER) / RADII))
            # Check points in upper/mid head zone where ties live (above shoulder plane y >= 154)
            if p[1] >= 154.0 and (p[2] <= -4.5 or abs(p[0]) >= 6.8):
                gather_pts.append(p)
                gather_owner.append(idx)
                gather_er.append(er)
    if len(gather_pts) < 5:
        return []
    G = np.array(gather_pts, dtype=float)
    owners = np.array(gather_owner, dtype=int)
    ers = np.array(gather_er, dtype=float)

    radius = 4.5
    best_hubs = []
    used_owners = set()
    for _ in range(2):
        best_key = None
        best_center = None
        best_members = None
        best_mean_er = 0.0
        for i in range(len(G)):
            if owners[i] in used_owners:
                continue
            d = np.linalg.norm(G - G[i], axis=1)
            mask = (d <= radius) & (~np.isin(owners, list(used_owners)))
            uniq = set(int(o) for o in owners[mask])
            if len(uniq) < 5:
                continue
            center = G[mask].mean(axis=0)
            mean_er = float(ers[mask].mean())
            # Prefer protruding tie crests above skull (high er) with many distinct cards
            m_ids = tuple(sorted(ids[o] for o in uniq))
            is_crest = (center[1] >= 158.0 and mean_er >= 1.40)
            key = (1 if is_crest else 0, len(uniq), round(mean_er, 3), m_ids)
            if best_key is None or key > best_key:
                best_key = key
                best_center = center
                best_members = uniq
                best_mean_er = mean_er
        if best_key is None or best_center is None:
            break

        ordered_m = sorted(best_members, key=lambda o: ids[o])
        # Compute hub cross-section spread vs root spread to distinguish true tie gathering from loose drape
        hub_pts = np.array([
            feats[o]['resampled'][int(np.argmin(np.linalg.norm(feats[o]['resampled'] - best_center, axis=1)))]
            for o in ordered_m
        ])
        root_pts = np.array([feats[o]['root'] for o in ordered_m])
        hub_spread = float(np.sqrt(np.mean(np.sum((hub_pts - hub_pts.mean(axis=0)) ** 2, axis=1))))
        root_spread = float(np.sqrt(np.mean(np.sum((root_pts - root_pts.mean(axis=0)) ** 2, axis=1))))
        spread_x = float(np.std(hub_pts[:, 0]))
        cx, cy, cz = best_center

        # Signature A: Protruding knot/crest clearly off the upper skull ellipsoid (high ponytail or high twintails)
        is_protruding_tie = (cy >= 162.5 and best_mean_er >= 1.50 and spread_x <= 4.2)
        # Signature B: True gathering pinch where wide roots narrow sharply into a tight waist (low ponytail/twintails)
        is_pinch_tie = (hub_spread <= 2.4 and root_spread >= 1.85 * max(hub_spread, 0.5) and len(best_members) >= 6)
        if is_protruding_tie or is_pinch_tie:
            kind = 'tail_center'
            if abs(cx) >= 5.0:
                kind = 'tail_left' if cx < 0 else 'tail_right'
            best_hubs.append({
                'kind': kind,
                'center_cm': [round(float(v), 2) for v in best_center],
                'member_count': len(best_members),
                'spread_x_cm': round(spread_x, 2),
                'ellipsoid_r': round(best_mean_er, 3),
                'pinch_ratio': round(root_spread / max(hub_spread, 0.1), 2),
                'members': best_members,
            })
            used_owners.update(best_members)
        else:
            break

    if len(best_hubs) == 2:
        x0, x1 = best_hubs[0]['center_cm'][0], best_hubs[1]['center_cm'][0]
        if x0 * x1 < 0 and abs(x0 - x1) >= 8.0:
            best_hubs.sort(key=lambda h: h['center_cm'][0])
            best_hubs[0]['kind'] = 'tail_left'
            best_hubs[1]['kind'] = 'tail_right'
        else:
            best_hubs = [max(best_hubs, key=lambda h: (h['member_count'], h['ellipsoid_r']))]
    return best_hubs


def _classify_card(idx, f, tie_hubs, parting_x):
    """Classify one hair card into primary region, secondary overlapping regions, confidence, and reason."""
    rx, ry, rz = f['root']
    mx, my, mz = f['mid']
    tx, ty, tz = f['tip']
    arc = f['arc_len']
    secondary = []

    if arc < 1.2 or not np.isfinite(f['pts_cm']).all():
        return 'unknown', [], 0.15, 'degenerate or ultra-short card'

    # 1. Check membership in any detected tie hub (ponytail / twin-tails / bun)
    for hub in tie_hubs:
        if idx in hub.get('wraps', ()):
            return 'bun', [hub['kind']], 0.85, 'paired upper loop'
        hc = np.array(hub['center_cm'], dtype=float)
        d_curve = float(np.linalg.norm(f['resampled'] - hc, axis=1).min())
        reach = 6.2 if len(tie_hubs) == 1 else 5.2
        if idx in hub['members'] or (d_curve <= reach and f['z_mean'] < 1.5 and arc >= 11.0):
            # Short high cards curling tightly around the gather knot -> bun
            if f['y_min'] >= 156.5 and arc < 22.0 and hub['kind'] == 'tail_center':
                return 'bun', ['crown'], 0.84, f'short wrap around central gather hub (d={d_curve:.1f}cm)'
            if f['y_min'] < 155.5 and arc >= 13.0:
                conf = min(0.95, 0.72 + 0.04 * max(0.0, reach - d_curve))
                return hub['kind'], [], round(conf, 3), f'passes through {hub["kind"]} gather hub (d={d_curve:.1f}cm)'

    # 2. Fringe (bangs across forehead in front of the face, above cheek line)
    if (tz > 5.0 or mz > 5.8) and ry >= 161.5 and ty >= 155.5 and abs(tx) <= 6.2 and abs(mx) <= 5.8:
        conf = 0.88 if (tz >= 6.2 and abs(mx) <= 5.0) else 0.74
        if abs(tx) >= 4.5:
            secondary.append('sidelock_left' if tx < 0 else 'sidelock_right')
        return 'fringe', secondary, conf, f'anterior forehead sweep (mz={mz:.1f}, tz={tz:.1f}, ty={ty:.1f})'

    # 3. Sidelocks (left / right cheek & temple framing strands)
    side_x = mx if abs(mx) >= abs(tx) * 0.7 else tx
    if (abs(mx) >= 4.4 or abs(tx) >= 4.8) and (mz >= -2.5 or tz >= -1.8) and ty < 164.5 and my < 168.5:
        region = 'sidelock_left' if side_x < 0 else 'sidelock_right'
        conf = 0.85 if (abs(side_x) >= 5.5 and tz >= 0.0) else 0.68
        if ty < 149.0 and tz < 0.0:
            secondary.append('back_loose')
        return region, secondary, conf, f'lateral cheek/temple drape (x={side_x:.1f}, tz={tz:.1f}, ty={ty:.1f})'

    # 4. Nape (short-to-medium posterior lower head / neck bob coverage: tips above shoulder y >= 136 cm)
    if mz <= 0.5 and tz <= 1.5 and 136.0 <= ty <= 162.5 and f['y_min'] >= 135.5 and arc < 48.0:
        conf = 0.80 if (tz <= -3.0 and ty <= 159.5) else 0.66
        if my >= 164.5:
            secondary.append('crown')
        return 'nape', secondary, conf, f'posterior nape/bob coverage (tz={tz:.1f}, ty={ty:.1f})'

    # 5. Back loose hair (long rear drape cascading below shoulders without a tight tie hub)
    if mz <= 0.5 and tz <= 2.0 and (ty < 151.5 or f['y_min'] < 150.5) and arc >= 15.0:
        conf = 0.84 if tz <= -2.5 else 0.66
        if abs(mx) >= 6.0 and tz > -1.0:
            secondary.append('sidelock_left' if mx < 0 else 'sidelock_right')
        return 'back_loose', secondary, conf, f'long untied rear cascade (tz={tz:.1f}, ymin={f["y_min"]:.1f})'

    # 6. Crown (top/upper skull volume cards)
    if my >= 163.5 and ty >= 157.5:
        conf = 0.82 if my >= 166.5 else 0.62
        if tz >= 4.0 and abs(tx) <= 6.5:
            secondary.append('fringe')
        return 'crown', secondary, conf, f'upper skull volume (my={my:.1f}, ty={ty:.1f})'

    # 7. Short front-lateral fringe/sidelock border fallback
    if tz > 3.0 and ty >= 150.0:
        if abs(mx) < 5.0:
            return 'fringe', ['crown'], 0.55, f'borderline front lock (mz={mz:.1f}, tz={tz:.1f})'
        return ('sidelock_left' if mx < 0 else 'sidelock_right'), ['fringe'], 0.55, f'borderline temple lock (mx={mx:.1f})'

    # 8. Rear fallback
    if tz < -2.0:
        return ('back_loose' if f['y_min'] < 152.5 else 'nape'), [], 0.52, f'borderline rear lock (tz={tz:.1f}, ty={ty:.1f})'

    return 'unknown', [], 0.30, f'ambiguous placement (mid=({mx:.1f},{my:.1f},{mz:.1f}))'


def _build_clumps(card_entries, feats, parting_x):
    """Order-invariant clump grouping with acyclic leader -> follower/flyaway hierarchy.

    Never merges across the parting plane (for fringe/crown) or across distinct regions.
    """
    n = len(card_entries)
    # Group indices strictly within each primary region (and split across parting_x for fringe/crown)
    buckets = {}
    for i, entry in enumerate(card_entries):
        reg = entry['region']
        if reg == 'unknown':
            continue
        side_key = 0
        if reg in ('fringe', 'crown'):
            # Prevent merging across the detected parting line
            side_key = -1 if feats[i]['root'][0] < parting_x else 1
        buckets.setdefault((reg, side_key), []).append(i)

    clump_counter = 0
    # Deterministic bucket order
    for (reg, side_key) in sorted(buckets):
        idxs = buckets[(reg, side_key)]
        # Build adjacency by root proximity, chord direction, and arc-sampled distance
        adj = {i: set() for i in idxs}
        for a_pos, i in enumerate(idxs):
            fi = feats[i]
            for j in idxs[a_pos + 1:]:
                fj = feats[j]
                d_root = float(np.linalg.norm(fi['root'] - fj['root']))
                cos_dir = float(np.dot(fi['chord_dir'], fj['chord_dir']))
                d_arc = float(np.linalg.norm(fi['resampled'] - fj['resampled'], axis=1).mean())
                if d_root <= 4.6 and cos_dir >= 0.72 and d_arc <= 4.4:
                    adj[i].add(j)
                    adj[j].add(i)

        # Connected components, ordered deterministically by smallest card_id
        visited = set()
        comps = []
        for i in sorted(idxs, key=lambda k: card_entries[k]['id']):
            if i in visited:
                continue
            comp = []
            stack = [i]
            visited.add(i)
            while stack:
                u = stack.pop()
                comp.append(u)
                for v in sorted(adj[u], key=lambda k: card_entries[k]['id']):
                    if v not in visited:
                        visited.add(v)
                        stack.append(v)
            comps.append(comp)

        # Sort components by their deterministic leader ID so clump IDs are order-invariant
        comp_records = []
        for comp in comps:
            # Choose leader by width + silhouette prominence, deterministic tie-break by card_id
            w_max = max(feats[k]['width_cm'] for k in comp) or 1.0
            p_max = max(feats[k]['prominence'] for k in comp) or 1.0
            def score_leader(k):
                return (
                    round(0.55 * (feats[k]['width_cm'] / w_max) + 0.45 * (feats[k]['prominence'] / p_max), 6),
                    card_entries[k]['id'],
                )
            leader_idx = max(comp, key=score_leader)
            comp_records.append((card_entries[leader_idx]['id'], leader_idx, comp))

        comp_records.sort(key=lambda item: item[0])
        for leader_id, leader_idx, comp in comp_records:
            clump_counter += 1
            clump_id = f'{reg}_{clump_counter:02d}'
            leader_w = max(feats[leader_idx]['width_cm'], 1e-4)
            for k in comp:
                card_entries[k]['clump_id'] = clump_id
                if k == leader_idx:
                    card_entries[k]['role'] = 'leader'
                    card_entries[k]['parent_id'] = None
                else:
                    card_entries[k]['parent_id'] = leader_id
                    if feats[k]['width_cm'] < 0.52 * leader_w:
                        card_entries[k]['role'] = 'flyaway'
                    else:
                        card_entries[k]['role'] = 'follower'

    # Unknown cards remain standalone leaders with no parent and locked-against-auto-move
    for i, entry in enumerate(card_entries):
        if entry['region'] == 'unknown':
            entry['clump_id'] = f'unknown_{entry["id"]}'
            entry['role'] = 'leader'
            entry['parent_id'] = None


def deck_card_ids(deck):
    """Return stable source card IDs, preserving original IDs across in-memory transformed decks."""
    saved = deck.origin.get('card_ids') if isinstance(deck.origin, dict) else None
    if isinstance(saved, list) and len(saved) == len(deck.cards):
        return list(saved)
    return stable_card_ids(deck.cards)


def analyze_deck(deck, *, proportions=None, locks=None, overrides=None):
    """Build a versioned, content-hashed region & clump map for a HairDeck Deck."""
    ids = deck_card_ids(deck)
    feats = [_card_features(seq, proportions=proportions) for _, seq, _ in deck.cards]
    parting_x = _detect_parting_x(feats)
    tie_hubs = _detect_tie_points(feats, ids)
    locked_regions = set(locks or ())
    override_map = dict(overrides or {})

    entries = []
    for idx, cid in enumerate(ids):
        reg, sec, conf, reason = _classify_card(idx, feats[idx], tie_hubs, parting_x)
        if cid in override_map:
            ov = override_map[cid]
            if ov not in REGIONS:
                raise ValueError(f'Unknown override region {ov!r} for card {cid}')
            reg = ov
            conf = 1.0
            reason = 'manual recipe override'
        entries.append({
            'id': cid,
            'region': reg,
            'secondary_regions': sec,
            'role': 'leader',
            'parent_id': None,
            'clump_id': None,
            'confidence': round(float(conf), 3),
            'reason': reason,
            'locked': (reg in locked_regions) or (reg == 'unknown'),
            'metrics': {
                'arc_len_cm': round(feats[idx]['arc_len'], 2),
                'width_cm': round(feats[idx]['width_cm'], 2),
                'root_cm': [round(float(v), 2) for v in feats[idx]['root']],
                'tip_cm': [round(float(v), 2) for v in feats[idx]['tip']],
            },
        })

    _build_clumps(entries, feats, parting_x)

    counts = {r: 0 for r in REGIONS}
    role_counts = {r: 0 for r in ROLES}
    low_conf = 0
    for e in entries:
        counts[e['region']] += 1
        role_counts[e['role']] += 1
        if e['confidence'] < 0.55:
            low_conf += 1

    group_map = {
        'version': GROUPS_VERSION,
        'cards_sha256': deck.origin['cards_sha256'],
        'card_count': len(entries),
        'head_frame': 'aster_bind_cm_v1',
        'parting_x_cm': parting_x,
        'parting_norm': round(float(np.clip(parting_x / 8.35, -1.0, 1.0)), 4),
        'tie_points': [
            {k: v for k, v in h.items() if k not in ('members', 'wraps')}
            for h in tie_hubs
        ],
        'locks': sorted(locked_regions),
        'overrides': override_map,
        'summary': {
            'regions': {k: v for k, v in counts.items() if v > 0},
            'roles': role_counts,
            'unknown_count': counts['unknown'],
            'low_confidence_count': low_conf,
        },
        'cards': entries,
    }
    validate_group_map(group_map, deck)
    return group_map


def validate_group_map(group_map, deck=None):
    """Strict validation: version, source hash, unique/complete IDs, finite values, acyclic DAG."""
    if not isinstance(group_map, dict) or group_map.get('version') != GROUPS_VERSION:
        raise ValueError(f'Unsupported hair group map version: {group_map.get("version")!r}')
    if deck is not None and group_map.get('cards_sha256') != deck.origin['cards_sha256']:
        raise ValueError(
            f'Hair group map hash mismatch: map={group_map.get("cards_sha256")!r} '
            f'!= source={deck.origin["cards_sha256"]!r}. Refusing edits on changed source.'
        )
    cards = group_map.get('cards')
    if not isinstance(cards, list) or not cards:
        raise ValueError('Hair group map has no cards')
    seen = set()
    by_id = {}
    for entry in cards:
        cid = entry.get('id')
        if not isinstance(cid, str) or not cid or cid in seen:
            raise ValueError(f'Duplicate or invalid card ID in group map: {cid!r}')
        seen.add(cid)
        by_id[cid] = entry
        if entry.get('region') not in REGIONS:
            raise ValueError(f'Unknown region {entry.get("region")!r} for {cid}')
        if entry.get('role') not in ROLES:
            raise ValueError(f'Unknown role {entry.get("role")!r} for {cid}')
        conf = entry.get('confidence')
        if type(conf) not in (int, float) or not math.isfinite(conf) or not 0.0 <= conf <= 1.0:
            raise ValueError(f'Invalid confidence {conf!r} for {cid}')
    if deck is not None:
        expected_ids = set(deck_card_ids(deck))
        if seen != expected_ids:
            missing = sorted(expected_ids - seen)[:5]
            extra = sorted(seen - expected_ids)[:5]
            raise ValueError(f'Hair group map IDs mismatch source (missing={missing}, extra={extra})')
    # Acyclic parent check
    for cid, entry in by_id.items():
        pid = entry.get('parent_id')
        if pid is None:
            continue
        if pid not in by_id:
            raise ValueError(f'Card {cid} references missing parent {pid}')
        visited = {cid}
        cur = pid
        while cur is not None:
            if cur in visited:
                raise ValueError(f'Cycle detected in hair clump hierarchy at {cur}')
            visited.add(cur)
            cur = by_id[cur].get('parent_id')
    if not math.isfinite(float(group_map.get('parting_x_cm', 0.0))):
        raise ValueError('Non-finite parting_x_cm')
    return True


def validate_region_controls(controls, group_map=None):
    """Validate region control dictionary against CONTROL_LIMITS and non-empty regions."""
    if not controls:
        return {}
    if not isinstance(controls, dict):
        raise ValueError('region_controls must be a dict keyed by region name')
    clean = {}
    present = {c['region'] for c in group_map['cards']} if group_map else None
    for reg, params in controls.items():
        if reg not in REGIONS or reg == 'unknown':
            raise ValueError(f'Invalid or non-editable hair region: {reg!r}')
        if not isinstance(params, dict):
            raise ValueError(f'Controls for {reg} must be a dict')
        if present is not None and reg not in present:
            raise ValueError(f'Target hair region {reg!r} is empty in this hairstyle')
        out = {}
        for k, v in params.items():
            if k == 'locked':
                if not isinstance(v, bool):
                    raise ValueError(f'{reg}.locked must be boolean')
                out[k] = v
                continue
            if k not in CONTROL_LIMITS:
                raise ValueError(f'Unknown hair region control {reg}.{k}')
            if type(v) not in (int, float) or not math.isfinite(v):
                raise ValueError(f'Non-finite value for {reg}.{k}: {v!r}')
            lo, hi = CONTROL_LIMITS[k]
            if not lo <= float(v) <= hi:
                raise ValueError(f'Out of range {reg}.{k}={v} (expected [{lo}, {hi}])')
            out[k] = float(v)
        clean[reg] = out
    return clean


def apply_region_controls(deck, group_map, controls, *, proportions=None):
    """Apply absolute, non-compounding per-region transforms to an immutable source Deck.

    Returns a new Deck with transformed cards while preserving deck.raw and cards_sha256
    as the immutable source identity. Never moves 'unknown' or locked cards.
    """
    validate_group_map(group_map, deck)
    clean = validate_region_controls(controls, group_map)
    if not clean:
        return deck

    ids = deck_card_ids(deck)
    by_id = {c['id']: c for c in group_map['cards']}
    locked_regions = set(group_map.get('locks', ()))

    new_cards = []
    for cid, (kind, seq, colors) in zip(ids, deck.cards):
        entry = by_id[cid]
        reg = entry['region']
        params = clean.get(reg)
        if not params or reg == 'unknown' or entry.get('locked') or reg in locked_regions or params.get('locked'):
            new_cards.append((kind, seq.copy(), None if colors is None else colors.copy()))
            continue

        arr = seq.copy()
        pts_cm = to_head_cm(arr[:, :3], proportions=proportions)
        root_cm = pts_cm[0].copy()
        seg = np.linalg.norm(np.diff(pts_cm, axis=0), axis=1)
        arc = np.r_[0.0, np.cumsum(seg)]
        s = arc / max(float(arc[-1]), 1e-8)  # 0 at root -> 1 at tip

        # Smooth ramp from 0 at root so scalp/root attachment stays anchored!
        ramp = s * s * (3.0 - 2.0 * s)

        # Length scales offset from root smoothly along arc
        length = params.get('length', 1.0)
        if length != 1.0:
            pts_cm = root_cm[None, :] + (pts_cm - root_cm[None, :]) * (1.0 + (length - 1.0) * (0.25 + 0.75 * s))[:, None]

        # Spread scales lateral distance from head center X
        spread = params.get('spread', 1.0)
        if spread != 1.0:
            pts_cm[:, 0] *= 1.0 + (spread - 1.0) * ramp

        # Absolute translations in cm (anchored smoothly at root)
        lift = params.get('lift', 0.0)
        forward = params.get('forward', 0.0)
        side_shift = params.get('side_shift', 0.0)
        if lift:
            pts_cm[:, 1] += lift * ramp
        if forward:
            pts_cm[:, 2] += forward * ramp
        if side_shift:
            pts_cm[:, 0] += side_shift * ramp

        # Curve: smooth S/C bend inward/outward along X/Z near the lower half of the lock
        curve = params.get('curve', 0.0)
        if curve:
            sign_x = -1.0 if (pts_cm[:, 0].mean() < 0.0) else 1.0
            belly = np.sin(np.pi * s) * s
            tip_curl = s * s
            # Positive curve hugs inward toward cheek/jaw; negative flares outward
            pts_cm[:, 0] -= sign_x * curve * 2.2 * tip_curl
            pts_cm[:, 2] += curve * 1.1 * belly

        arr[:, :3] = from_head_cm(pts_cm, proportions=proportions)

        # Width & tip taper
        width = params.get('width', 1.0)
        tip_taper = params.get('tip_taper', 1.0)
        if width != 1.0 or tip_taper != 1.0:
            w_scale = width * (1.0 + (tip_taper - 1.0) * (s ** 1.5))
            arr[:, 3] = np.clip(arr[:, 3] * w_scale, 0.00018, 0.34)
            arr[:, 4] = np.clip(arr[:, 4] * np.sqrt(np.maximum(w_scale, 0.25)), 0.00014, 0.34)

        new_cards.append((kind, arr, None if colors is None else colors.copy()))

    origin = dict(deck.origin)
    origin['card_ids'] = ids
    return Deck(new_cards, deck.raw, origin)


def colorize_deck_by_region(deck, group_map):
    """Return a copy of Deck with each card tinted by its classified region color for visual QA."""
    validate_group_map(group_map, deck)
    ids = deck_card_ids(deck)
    by_id = {c['id']: c for c in group_map['cards']}
    colored = []
    for cid, (kind, seq, _) in zip(ids, deck.cards):
        entry = by_id[cid]
        base = np.array(REGION_COLORS[entry['region']], dtype=float)
        # Slightly brighten leaders and darken followers/flyaways so clump hierarchy is also readable!
        gain = 1.0 if entry['role'] == 'leader' else (0.78 if entry['role'] == 'follower' else 0.58)
        root_col = np.clip(base * (gain * 0.85), 0.0, 1.0)
        tip_col = np.clip(base * min(1.08, gain * 1.05), 0.0, 1.0)
        cols = np.vstack([root_col, tip_col])
        colored.append((kind, seq.copy(), cols))
    return Deck(colored, deck.raw, dict(deck.origin))


def save_group_map(path, group_map):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(group_map, indent=2, allow_nan=False), encoding='utf8')
    return path


def load_group_map(path, deck=None):
    data = json.loads(Path(path).read_text(encoding='utf8'))
    validate_group_map(data, deck)
    return data


def render_region_diagnostic(deck, group_map, out_path, title=''):
    """Render front/side/rear orthographic region-colored cards with parting & tie markers."""
    from PIL import Image, ImageDraw
    validate_group_map(group_map, deck)
    by_id = {c['id']: c for c in group_map['cards']}
    ids = stable_card_ids(deck.cards)
    W, H = 320, 360
    views = [('Front 0 deg', 'front'), ('Side +90 deg', 'side'), ('Rear 180 deg', 'rear')]
    canvas = Image.new('RGB', (W * 3 + 180, H + 36), (18, 24, 38))
    dr = ImageDraw.Draw(canvas)
    dr.text((10, 6), title or f'Hair regions ({len(deck.cards)} cards)', fill=(235, 242, 255))
    for vi, (vlabel, mode) in enumerate(views):
        x0 = vi * W
        dr.text((x0 + 10, 26), vlabel, fill=(185, 200, 222))
        segs = []
        for cid, (_, seq, _) in zip(ids, deck.cards):
            reg = by_id[cid]['region']
            role = by_id[cid]['role']
            gain = 1.0 if role == 'leader' else (0.76 if role == 'follower' else 0.56)
            col = tuple(int(c * 255 * gain) for c in REGION_COLORS[reg])
            pts = to_head_cm(seq[:, :3])
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                if mode == 'front':
                    u0, v0, z0, u1, v1, z1 = p0[0], p0[1], p0[2], p1[0], p1[1], p1[2]
                elif mode == 'side':
                    u0, v0, z0, u1, v1, z1 = p0[2], p0[1], -p0[0], p1[2], p1[1], -p1[0]
                else:
                    u0, v0, z0, u1, v1, z1 = -p0[0], p0[1], -p0[2], -p1[0], p1[1], -p1[2]
                depth = 0.5 * (z0 + z1)
                px0, py0 = x0 + W * 0.5 + u0 * 6.0, 34 + (186.0 - v0) * 4.8
                px1, py1 = x0 + W * 0.5 + u1 * 6.0, 34 + (186.0 - v1) * 4.8
                w_px = max(2, min(8, int(round(seq[k, 3] * 180))))
                segs.append((depth, px0, py0, px1, py1, col, w_px))
        segs.sort(key=lambda s: s[0])
        for _, px0, py0, px1, py1, col, w_px in segs:
            dr.line([(px0, py0), (px1, py1)], fill=col, width=w_px)
        if mode == 'front':
            px_part = x0 + W * 0.5 + group_map['parting_x_cm'] * 6.0
            dr.line([(px_part, 46), (px_part, 128)], fill=(255, 255, 255), width=2)
        for tp in group_map['tie_points']:
            cx, cy, cz = tp['center_cm']
            u = cx if mode == 'front' else (cz if mode == 'side' else -cx)
            px, py = x0 + W * 0.5 + u * 6.0, 34 + (186.0 - cy) * 4.8
            dr.ellipse((px - 6, py - 6, px + 6, py + 6), outline=(255, 255, 255), width=2)
    lx, ly = W * 3 + 12, 42
    for reg, rgb in REGION_COLORS.items():
        cnt = group_map['summary']['regions'].get(reg, 0)
        if cnt == 0:
            continue
        col = tuple(int(c * 255) for c in rgb)
        dr.rectangle((lx, ly, lx + 14, ly + 14), fill=col)
        dr.text((lx + 20, ly), f'{reg}: {cnt}', fill=(235, 240, 250))
        ly += 22
    dr.text((lx, ly + 10), f'part_x: {group_map["parting_x_cm"]} cm', fill=(200, 220, 255))
    dr.text((lx, ly + 28), f'ties: {len(group_map["tie_points"])}', fill=(200, 220, 255))
    dr.text((lx, ly + 46), f'unknown: {group_map["summary"]["unknown_count"]}', fill=(200, 220, 255))
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format='PNG')
    return out_path
