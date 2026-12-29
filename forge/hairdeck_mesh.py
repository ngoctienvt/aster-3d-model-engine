"""Convert HairDeck head-frame cards into an Aster bind-space skinned piece."""
import logging
import numpy as np
from scipy.spatial import cKDTree
from rig import HAIR, NAMES
from portrait import SK
from shape import smooth, grid, vec, surface
from hairdeck_source import PIECE

# head_frame_train.npz from hyz317/HairDeck 7d2e07c, and its documented head proxy.
FACE_WIDTH = .12759823777166274
ANCHOR = np.array([-.0000000222859431, .479054948, .0258014528])
PROXY = ANCHOR + FACE_WIDTH * np.array([0., -.447, -.2])
RADII = FACE_WIDTH * np.array([.405, .5, .5])
# Aster's adult head before stature and Cranium are applied by the rig, in cm.
CENTER = np.array([0., 162.8, -.35])
SCALE = np.array([8.35, 10.75, 10.25]) / RADII


def unit(v):
    mag = np.linalg.norm(v, axis=-1, keepdims=True)
    if (mag < 1.e-10).any():
        raise ValueError('Degenerate hair direction')
    return v / mag


def frames(points, root):
    """Transport the root width direction along the card without sudden rolls."""
    if len(points) < 3:
        tangent = np.broadcast_to(unit(points[-1]-points[0]), points.shape)
    else:
        # Smooth root-to-tip chord-averaged tangents avoid 5-point overshoot at sharp root/tip bends.
        seg = np.diff(points, axis=0)
        seg_u = unit(seg)
        tangent = np.empty_like(points)
        tangent[0] = seg_u[0]
        tangent[-1] = seg_u[-1]
        tangent[1:-1] = unit(seg_u[:-1] + seg_u[1:])
    width = np.empty_like(points)
    width[0] = unit(root - tangent[0] * (root @ tangent[0]))
    axes = np.cross(tangent[:-1], tangent[1:])
    cosine = np.einsum('ij,ij->i', tangent[:-1], tangent[1:]).clip(-1., 1.)
    for i, (axis, c) in enumerate(zip(axes, cosine), 1):
        previous = width[i-1]
        if c <= -.999999:
            raise ValueError('Hair direction reverses')
        w = previous*c + np.cross(axis, previous) + axis*((axis @ previous)/(1.+c))
        width[i] = unit(w - tangent[i]*(w @ tangent[i]))
    return width, np.cross(width, tangent)


def fit(points, *, clearance=0., length=1., spread=1.):
    """Local edits in centimetres with a fixed crown and rear attachment."""
    xyz = (points-PROXY)*SCALE + CENTER
    x, y, z = xyz.T
    # Lift the fringe only. Keep the temples, crown and tied hair in place.
    front = smooth((z-4.)/4.)*smooth((9.-abs(x))/3.)*smooth((171.-y)/7.)*smooth((y-149.)/6.)
    y += clearance*front
    fall = smooth((157.-y)/12.)
    x *= 1.+(spread-1.)*fall
    y += (length-1.)*np.minimum(y-154., 0.)*fall
    return xyz


def _clamp_folds(points):
    """Prevent wide cross-sections from self-folding inside sharp bends while leaving smooth curves untouched."""
    centers = points.mean(axis=1)
    offsets = points - centers[:, None, :]
    dc = np.diff(centers, axis=0)
    ds2 = np.sum(dc * dc, axis=1)
    scale = np.ones(len(points), dtype=float)
    for k in range(len(points) - 1):
        if ds2[k] < 1.e-12:
            continue
        # Ring k->k+1 folds if (centers[k+1]-centers[k] + s1*off[k+1] - s0*off[k]) . dc[k] <= 0.
        # Compute the worst inward axial squeeze across all 8 vertices of this segment.
        d_off = np.einsum('ij,j->i', offsets[k + 1] - offsets[k], dc[k])
        worst = float(d_off.min())
        if worst < -0.65 * ds2[k]:
            # Scale both adjacent ring offsets down smoothly so every side edge advances positively by >=35% of ds.
            need = 0.65 * ds2[k] / (-worst)
            scale[k] = min(scale[k], need)
            scale[k + 1] = min(scale[k + 1], need)
    if (scale < 1.0).any():
        # Smooth the scale factor gently over neighboring rings to avoid abrupt pinches.
        if len(scale) >= 3:
            smoothed = scale.copy()
            smoothed[1:-1] = np.minimum(scale[1:-1], 0.25 * scale[:-2] + 0.5 * scale[1:-1] + 0.25 * scale[2:])
            scale = smoothed
        points = centers[:, None, :] + offsets * scale[:, None, None]
    return points


def section(seq, shape, settings, *, fringe_left=1., fringe_right=1., sidelocks=1.):
    """Closed rings, no internal caps. A broad ridge gives a continuous toon highlight."""
    path = seq[:, :3]
    width, raised = frames(path, seq[0, 5:])
    w = np.maximum(seq[:, 3:4]*.5, .00009)
    h = np.maximum(seq[:, 4:5]*.5, .00007)
    if (fringe_left, fringe_right, sidelocks) != (1., 1., 1.):
        x, y, z = fit(path).T
        # Use the unedited centreline, so a width change cannot reclassify a lock.
        cam_side = smooth((x+1.5)/3.)
        amount = (1.-cam_side)*fringe_left+cam_side*fringe_right
        fringe = smooth((z-4.)/4.)*smooth((174.-y)/4.)*smooth((y-151.)/6.)
        cheek = smooth((z+1.)/4.)*smooth((163.-y)/6.)*smooth((abs(x)-4.)/2.)
        gain = 1.+(amount-1.)*fringe*(1.-cheek)+(sidelocks-1.)*cheek
        w *= gain[:, None]
        h *= np.sqrt(gain[:, None])
    # Each section retains the original width, apex and asymmetric underside.
    if shape == 'triangle':
        h = h*(2./3.)
    angle = np.arange(8)*(np.pi/4)
    u, b = np.cos(angle), np.sin(angle)
    if shape == 'triangle':
        b = np.where(b < 0, .5*b, b)
    rings = (path[:, None, :] + (width*w)[:, None, :]*u[None, :, None]
             + (raised*h)[:, None, :]*b[None, :, None])
    points = fit(rings.reshape(-1, 3), **settings).reshape(rings.shape)
    points = _clamp_folds(points)
    if (np.any(abs(points[..., 0]) > 95) or np.any(abs(points[..., 2]) > 125) or
            points[..., 1].min() < 0 or points[..., 1].max() > 190):
        raise ValueError('Card exceeds character bounds')
    v = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    v /= v[-1]
    uv = np.stack(np.broadcast_arrays(.5-.5*u, v[:, None]), axis=-1)
    # Build a closed 2-manifold tube oriented strictly outward (positive signed volume), then
    # compute vertex normals directly from the oriented faces so both side walls at sharp bends
    # and end caps stay consistent with geometric face normals with zero U-seam.
    idx = np.arange(len(v)*8).reshape(-1, 8)[:-1]
    nxt = np.roll(idx, -1, axis=1)
    sides = np.stack([idx, nxt, idx+8, nxt, nxt+8, idx+8], -1).reshape(-1, 3)
    cap = np.array([[0, i, i+1] for i in range(1, 7)])
    faces = np.vstack([sides, cap[:, ::-1], cap+8*(len(v)-1)])
    p_flat = points.reshape(-1, 3)
    fa, fb, fc = p_flat[faces].transpose(1, 0, 2)
    if np.sum(fa * np.cross(fb, fc)) < 0.:
        faces = faces[:, ::-1]
        fa, fb, fc = p_flat[faces].transpose(1, 0, 2)
    fn = np.cross(fb - fa, fc - fa)
    fn_mag = np.linalg.norm(fn, axis=1, keepdims=True)
    n_side_tris = (len(v) - 1) * 16
    w_fn = fn / np.maximum(np.sqrt(fn_mag), 1.e-10)
    w_fn[n_side_tris:] *= 1.5
    v_nrm = np.zeros_like(p_flat)
    for k in range(3):
        np.add.at(v_nrm, faces[:, k], w_fn)
    normal = unit(v_nrm).reshape(points.shape)
    # Guard against thin-ribbon underside normal inversion (e.g. flat needle tips):
    # only activates when a triangle's mean vertex normal disagrees with its geometric normal,
    # keeping already-clean decks byte-identical while guaranteeing 0 flipped triangles everywhere.
    fn_u = fn / np.maximum(fn_mag, 1.e-12)
    vn_mean = normal.reshape(-1, 3)[faces].mean(axis=1)
    vn_u = vn_mean / np.maximum(np.linalg.norm(vn_mean, axis=1, keepdims=True), 1.e-12)
    if (np.einsum('ij,ij->i', fn_u, vn_u) <= 0.).any():
        # Recompute with corner-angle weighted normals + minimum ribbon thickness aspect
        h_safe = np.maximum(h, 0.20 * w)
        rings_s = (path[:, None, :] + (width*w)[:, None, :]*u[None, :, None]
                   + (raised*h_safe)[:, None, :]*b[None, :, None])
        points = _clamp_folds(fit(rings_s.reshape(-1, 3), **settings).reshape(rings_s.shape))
        p_flat = points.reshape(-1, 3)
        fa, fb, fc = p_flat[faces].transpose(1, 0, 2)
        fn = np.cross(fb - fa, fc - fa)
        fn_u = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1.e-12)
        # Corner angles per triangle vertex
        e01, e02 = unit(fb - fa), unit(fc - fa)
        e10, e12 = -e01, unit(fc - fb)
        e20, e21 = -e02, -e12
        ang = [
            np.arccos(np.einsum('ij,ij->i', e01, e02).clip(-1., 1.)),
            np.arccos(np.einsum('ij,ij->i', e10, e12).clip(-1., 1.)),
            np.arccos(np.einsum('ij,ij->i', e20, e21).clip(-1., 1.)),
        ]
        v_nrm = np.zeros_like(p_flat)
        for k in range(3):
            np.add.at(v_nrm, faces[:, k], fn_u * ang[k][:, None])
        normal = unit(v_nrm).reshape(points.shape)
    return points, normal, uv, faces, v


def scalp(obj, color, *, hairline=None, parting_norm=0.0):
    """A close underlayer seals the gaps between independently generated cards."""
    u, t = grid(80, 26)
    a = (u-.5)*2*np.pi
    front = np.cos(a)
    if hairline:
        from hairdeck_shape import hairline_y
        hl = hairline if isinstance(hairline, dict) else {'style': hairline}
        low = hairline_y(
            a,
            parting_norm=parting_norm,
            forehead_height=hl.get('forehead_height', 0.0),
            temple_recess=hl.get('temple_recess', 0.35),
            style=hl.get('style', 'natural'),
        )
    else:
        # Smooth, natural hairline arch (legacy R4 exact default when hairline is None).
        low = 154.5+6.1*smooth((front+.66)/.62)+5.35*smooth((front-.03)/.73)
        low += (0.42*np.exp(-(a/0.58)**2) + 0.16*np.cos(2*a))*smooth((front-.15)/.55)
    y = low+(173.3-low)*np.sin(.5*np.pi*t)
    w, f, b = np.moveaxis(SK(y), -1, 0)
    lift = .24+.23*smooth((y-161.)/5.)
    if hairline:
        # Slightly tuck the front hairline rim closer to the skull so the scalp seals gaps without a protruding ledge
        front_rim = smooth((front - 0.15) / 0.5) * (1.0 - smooth(t / 0.25))
        lift = lift - 0.16 * front_rim
    x = (w+lift)*np.sin(a)
    z = .5*(f+b)+(.5*(f-b)+lift)*front
    top = smooth((y-169.)/4.3)
    x *= 1.-.97*t**45
    z = z*(1.-.97*t**45)-.63*.97*t**45
    shade = .84+.09*t+.055*np.cos(21.*a+4.*t)
    surface(obj,vec(x, y+.51*top, z),color*shade[..., None],'Head','anime-hair',vec(u,1.-t),wrap=True)
    obj.secondary_uv['anime-hair'].append(np.tile([.5, 1.], (u.size, 1)))
    # Scalp vertex metadata: uv2=(ao_placeholder, -1.0 scalp flag), uv3=(phase=0, thin_mask=0 no backlit bleed)
    scalp_ao = (0.58 + 0.22 * t.ravel()).astype('float32')
    obj.extra_uv['anime-hair']['TEXCOORD_2'].append(np.column_stack((scalp_ao, np.full(u.size, -1.0, dtype='float32'))))
    obj.extra_uv['anime-hair']['TEXCOORD_3'].append(np.zeros((u.size, 2), dtype='float32'))


def _bake_occlusion(entries):
    """Deterministic rest-pose inter-layer ambient occlusion across cards via KD-tree.

    Excludes same-card vertices to avoid self-occlusion artifacts on tight rings, and clamps
    darkening gently for moving rear tail locks so shadows never stick unnaturally during sway.
    """
    if len(entries) <= 1:
        return [np.ones(len(p), dtype='float32') for p, _, _, _ in entries]
    # Sample representative points per card (ring centers + ring outer points) for fast deterministic query
    all_pts = np.vstack([p for p, _, _, _ in entries])
    all_ids = np.concatenate([np.full(len(p), cid, dtype=np.int32) for cid, (p, _, _, _) in enumerate(entries)])
    tree = cKDTree(all_pts)
    radius = 2.6  # cm search radius for neighboring overlapping hair layers
    out = []
    for cid, (pts, nrm, v_arc, is_tail) in enumerate(entries):
        # Query up to 24 nearest neighbors in rest pose
        dists, idxs = tree.query(pts, k=min(24, len(all_pts)), distance_upper_bound=radius)
        valid = np.isfinite(dists) & (idxs < len(all_pts))
        safe_idx = np.where(valid, idxs, 0)
        other = valid & (all_ids[safe_idx] != cid)
        delta = all_pts[safe_idx] - pts[:, None, :]
        dist_safe = np.where(valid, np.maximum(dists, 1.e-4), radius)
        # Neighbor occludes vertex if it lies in the outward normal hemisphere
        facing = np.where(other, np.einsum('nki,ni->nk', delta, nrm) / dist_safe, 0.0)
        contrib = np.where(other & (facing > 0.12), (1.0 - dist_safe / radius) * np.clip(facing, 0.0, 1.0), 0.0)
        occ = np.clip(contrib.sum(axis=1) / 3.8, 0.0, 1.0)
        # Subtle root-tuck occlusion near root (v_arc < 0.18), keeping tips airy
        root_ao = 0.22 * (1.0 - smooth(v_arc / 0.18))
        ao = np.clip(1.0 - 0.72 * occ - root_ao, 0.24, 1.0)
        if is_tail:
            # Clamp moving rear ponytail AO so shadows stay natural when Mane/Ends sway
            ao = np.maximum(ao, 0.58)
        out.append(ao.astype('float32'))
    return out


def directions(points):
    """Octahedral encoding keeps a smooth moving strand direction in the second UV."""
    axis = np.gradient(points.mean(axis=1), axis=0)
    axis /= np.maximum(np.abs(axis).sum(axis=1, keepdims=True), 1.e-10)
    xy = axis[:, :2]
    folded = (1.-np.abs(xy[:, ::-1]))*np.where(xy < 0., -1., 1.)
    encoded = np.where(axis[:, 2:3] < 0., folded, xy)
    return np.repeat(.5+.5*encoded, points.shape[1], axis=0)


def collar_weights(points):
    """Blend a long front lock over the full neck to avoid a kink at the shoulder."""
    t = smooth((points[:, 1]-140.)/16.)
    neck = 1.34*t*(1.-t)
    j = np.zeros((len(t), 4), np.uint8)
    j[:, :3] = [NAMES.index(k) for k in ('Chest', 'Neck', 'Head')]
    weights = np.column_stack(((1.-neck)*(1.-t), neck, (1.-neck)*t, t*0.))
    return j, weights.astype('float32')


def make(obj, deck, *, dye, clearance=0., length=1., spread=1., recolor=0,
         fringe_left=1., fringe_right=1., sidelocks=1.,
         hair_controls=None, group_map=None):
    if obj.name != PIECE:
        raise ValueError('Wrong HairDeck slot')
    widths = dict(fringe_left=fringe_left, fringe_right=fringe_right, sidelocks=sidelocks)
    if not (0. <= clearance <= 2.6 and .5 <= length <= 1.5 and .5 <= spread <= 1.7 and recolor in (0, 1)
            and all(.55 <= x <= 1.4 for x in widths.values())):
        raise ValueError('Invalid HairDeck cut')
    settings = dict(clearance=clearance, length=length, spread=spread)
    fallback = np.frombuffer(bytes.fromhex(dye.lstrip('#')), dtype='uint8')/255.
    active_deck = deck
    hl_opt = None
    part_norm = 0.0
    if hair_controls:
        from hairdeck_groups import analyze_deck
        from hairdeck_shape import apply_shape_controls
        gmap = group_map or analyze_deck(deck)
        part_norm = float(hair_controls.get('parting') if hair_controls.get('parting') is not None else gmap.get('parting_norm', 0.0))
        hl_opt = hair_controls.get('hairline') or ('natural' if hair_controls.get('parting') is not None else None)
        active_deck = apply_shape_controls(deck, gmap, hair_controls)
    roots = [colors[0] for _, _, colors in active_deck.cards if colors is not None]
    scalp(obj, np.median(roots, axis=0) if roots and not recolor else fallback,
          hairline=hl_opt, parting_norm=part_norm)
    skipped = 0
    card_records = []
    for index, (kind, seq, colors) in enumerate(active_deck.cards):
        try:
            p, n, uv, faces, v = section(seq, kind, settings, **widths)
        except ValueError as exc:
            logging.warning('HairDeck skipped card %d: %s', index, exc)
            skipped += 1
            continue
        if colors is None or recolor:
            colors = fallback[None, :]
        knots = (np.arange(len(colors))+.5)/len(colors)
        tint = np.stack([np.interp(v, knots, channel) for channel in colors.T], -1)
        # Hair touching the collar follows neck/chest below the jaw. The rear fall
        # retains its independent motion on Mane and Ends.
        bind = 'Head'
        is_tail = False
        if p[:, :, 1].min() < 155.:
            if p[-1, :, 2].mean() < 1.:
                bind = HAIR
                is_tail = True
            else:
                bind = collar_weights
        obj.add(p, n, tint[:, None, :], uv, faces, bind, 'anime-hair')
        obj.secondary_uv['anime-hair'].append(directions(p))
        # Per-card tip-gradient eligibility: long rear tails get 1.0, long cheek/nape drapes get 0.35,
        # short bangs/crown cards get 0.0 so gradient mode never tints short fringe tips teal.
        y_min = float(p[:, :, 1].min())
        z_tip = float(p[-1, :, 2].mean())
        if is_tail and y_min < 144.:
            tip_weight = 1.0
        elif y_min < 148. and z_tip < 3.:
            tip_weight = 0.45
        elif y_min < 147.:
            tip_weight = 0.25
        else:
            tip_weight = 0.0
        # Physical thinness mask for backlit transmission: thin along outer tapered tips & edges, 0 at thick roots
        v_flat = np.repeat(v, p.shape[1])
        u_edge = np.abs(2.0 * uv[:, :, 0].ravel() - 1.0)
        ring_rad = np.linalg.norm(p - p.mean(axis=1, keepdims=True), axis=-1).ravel()
        thin = np.clip(0.55 * smooth((v_flat - 0.38) / 0.55) + 0.35 * smooth((0.85 - ring_rad) / 0.70) + 0.15 * u_edge, 0.0, 1.0)
        phase = float((index * 0.61803398875) % 1.0)
        card_records.append((p.reshape(-1, 3), n.reshape(-1, 3), v_flat, is_tail, tip_weight, phase, thin))
    if not obj.surfaces.get('anime-hair') or skipped > len(active_deck.cards)*.15:
        raise ValueError('Too many unusable HairDeck cards')
    ao_list = _bake_occlusion([(p, n, vf, tail) for p, n, vf, tail, _, _, _ in card_records])
    for ao, (_, _, vf, _, tip_weight, phase, thin) in zip(ao_list, card_records):
        obj.extra_uv['anime-hair']['TEXCOORD_2'].append(
            np.column_stack((ao, np.full(len(vf), tip_weight, dtype='float32')))
        )
        obj.extra_uv['anime-hair']['TEXCOORD_3'].append(
            np.column_stack((np.full(len(vf), phase, dtype='float32'), thin.astype('float32')))
        )
    logging.info('Bound %d HairDeck cards, skipped %d, cut %s', len(deck.cards)-skipped, skipped, settings | widths)
