"""Procedural high-resolution albedo and metallic-embroidery textures for the Chibi Xianxia set."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_face_texture(size=1024):
    """Generate 1024x1024 RGBA face map in chibi bind-space UV.

    u = x / 22.0 + 0.5  (x in [-11, 11] cm)
    v = (y - 148.5) / 24.8  (y in [148.5, 173.3] cm)
    Row 0 corresponds to v = 0 (chin), row size-1 corresponds to v = 1 (crown).
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    u = (xx + 0.5) / size
    v = (yy + 0.5) / size
    x = (u - 0.5) * 22.0
    y = 148.5 + v * 24.8
    ax = np.abs(x)

    # Warm luminous porcelain chibi skin base
    base = np.zeros((size, size, 3), dtype=np.float32)
    base[..., 0] = 0.994
    base[..., 1] = 0.882
    base[..., 2] = 0.812

    # Soft warm ambient contour toward temples, hairline, and under-chin
    edge_warm = smoothstep(5.6, 9.8, ax) * 0.20 + smoothstep(166.2, 171.8, y) * 0.13
    chin_shade = smoothstep(150.1, 148.6, y) * 0.11
    contour_col = np.array([0.89, 0.67, 0.60], dtype=np.float32)
    base = base * (1.0 - (edge_warm + chin_shade)[..., None]) + contour_col * (edge_warm + chin_shade)[..., None]

    # Soft rosy peach chibi blush across plump cheeks and nose
    cheek_blush = np.exp(-((ax - 4.75) / 2.35) ** 2 - ((y - 154.55) / 1.42) ** 2)
    cheek_blush += 0.35 * np.exp(-((ax - 3.95) / 2.95) ** 2 - ((y - 154.25) / 1.85) ** 2)
    nose_blush = np.exp(-(x / 1.10) ** 2 - ((y - 154.55) / 0.82) ** 2)
    blush_col = np.array([0.96, 0.54, 0.52], dtype=np.float32)
    blush_w = np.clip(0.45 * cheek_blush + 0.14 * nose_blush, 0.0, 0.60)
    base = base * (1.0 - blush_w[..., None]) + blush_col * blush_w[..., None]

    # Subtle warm nose tip highlight and delicate under-nose shade
    nose_hi = np.exp(-(x / 0.42) ** 2 - ((y - 154.82) / 0.38) ** 2)
    base = np.clip(base + np.array([0.045, 0.038, 0.032]) * nose_hi[..., None], 0.0, 1.0)
    nose_sh = np.exp(-(x / 0.56) ** 2 - ((y - 154.12) / 0.22) ** 2)
    base *= 1.0 - 0.10 * nose_sh[..., None]

    # Velvety peach-rose eyeshadow above outer upper eyelid
    shadow_orbit = np.exp(-((ax - 4.85) / 2.35) ** 2 - ((y - 159.45) / 1.15) ** 2)
    eyeshadow_col = np.array([0.88, 0.41, 0.38], dtype=np.float32)
    base = base * (1.0 - 0.42 * shadow_orbit[..., None]) + eyeshadow_col * (0.42 * shadow_orbit[..., None])

    # Iconic fiery crimson-red outer winged eye makeup (clearly visible framing the outer eye corners!)
    t_wing = np.clip((ax - 5.15) / 2.45, 0.0, 1.0)
    wing_y = 158.95 + 0.20 * np.sin(np.pi * t_wing * 0.5) + 1.05 * (t_wing ** 1.45)
    wing_half_h = 0.42 * (1.0 - 0.82 * (t_wing ** 1.2)) * smoothstep(4.85, 5.45, ax) * (1.0 - smoothstep(7.25, 7.68, ax))
    dist_wing = np.abs(y - wing_y)
    crimson_wing = (1.0 - smoothstep(wing_half_h * 0.38, wing_half_h + 0.12, dist_wing)) * smoothstep(4.95, 5.45, ax) * (1.0 - smoothstep(7.30, 7.68, ax))

    # Rich rosy-crimson outer-lower eye accent
    lower_red = np.exp(-((ax - 5.75) / 1.15) ** 2 - ((y - 156.95) / 0.72) ** 2)
    crimson_col = np.array([0.82, 0.15, 0.14], dtype=np.float32)
    wing_w = np.clip(0.92 * crimson_wing + 0.48 * lower_red, 0.0, 0.94)
    base = base * (1.0 - wing_w[..., None]) + crimson_col * wing_w[..., None]

    # Delicate double eyelid crease line above the eyes
    t_crease = np.clip((ax - 1.75) / 4.2, 0.0, 1.0)
    crease_y = 159.85 + 0.88 * np.sin(np.pi * (0.12 + 0.78 * t_crease))
    crease_w = (1.0 - smoothstep(0.03, 0.11, np.abs(y - crease_y))) * smoothstep(1.7, 2.25, ax) * (1.0 - smoothstep(5.55, 6.05, ax))
    crease_col = np.array([0.66, 0.35, 0.30], dtype=np.float32)
    base = base * (1.0 - 0.50 * crease_w[..., None]) + crease_col * (0.50 * crease_w[..., None])

    # Soft warm-brown arched chibi eyebrows (slightly fuller & warmer like reference)
    t_brow = np.clip((ax - 1.55) / 4.75, 0.0, 1.0)
    brow_y = 161.35 + 0.92 * np.sin(np.pi * (0.08 + 0.84 * t_brow)) - 0.14 * (t_brow ** 2)
    brow_thick = 0.36 * (1.0 - 0.50 * (t_brow ** 1.55)) * smoothstep(1.45, 2.00, ax) * (1.0 - smoothstep(5.65, 6.38, ax))
    brow_mask = (1.0 - smoothstep(brow_thick * 0.42, brow_thick + 0.12, np.abs(y - brow_y))) * smoothstep(1.45, 1.95, ax) * (1.0 - smoothstep(5.80, 6.40, ax))
    brow_col = np.array([0.30, 0.18, 0.13], dtype=np.float32)
    base = base * (1.0 - 0.88 * brow_mask[..., None]) + brow_col * (0.88 * brow_mask[..., None])

    # Sweet gentle chibi smile + soft rosy coral lips
    mouth_u = np.clip(ax / 1.55, 0.0, 1.0)
    smile_y = 152.28 + 0.38 * (mouth_u ** 2.0) - 0.05 * np.exp(-(ax / 0.45) ** 2)
    lip_dy = y - smile_y
    lip_width = np.clip(1.0 - mouth_u ** 1.9, 0.0, 1.0)
    upper_lip_h = (0.30 + 0.08 * np.exp(-((ax - 0.38) / 0.25) ** 2)) * lip_width
    lower_lip_h = 0.42 * (lip_width ** 1.25)
    lip_h = np.where(lip_dy >= 0, upper_lip_h, lower_lip_h)
    lip_mask = (1.0 - smoothstep(lip_h * 0.55, lip_h + 0.14, np.abs(lip_dy))) * smoothstep(0.0, 0.25, lip_width)
    lip_col = np.where(
        (lip_dy >= 0)[..., None],
        np.array([0.89, 0.44, 0.42], dtype=np.float32),
        np.array([0.94, 0.53, 0.49], dtype=np.float32),
    )
    base = base * (1.0 - 0.72 * lip_mask[..., None]) + lip_col * (0.72 * lip_mask[..., None])

    line_mask = (1.0 - smoothstep(0.035, 0.10, np.abs(lip_dy))) * (1.0 - smoothstep(1.22, 1.58, ax))
    corner_dot = np.exp(-((ax - 1.52) / 0.16) ** 2 - ((y - 152.65) / 0.14) ** 2)
    mouth_ink = np.array([0.52, 0.20, 0.20], dtype=np.float32)
    ink_w = np.clip(0.84 * line_mask + 0.40 * corner_dot, 0.0, 0.88)
    base = base * (1.0 - ink_w[..., None]) + mouth_ink * ink_w[..., None]

    lip_hi = np.exp(-(x / 0.42) ** 2 - ((y - 152.02) / 0.13) ** 2)
    base = np.clip(base + np.array([0.08, 0.06, 0.055]) * lip_hi[..., None], 0.0, 1.0)
    chin_dip = np.exp(-(x / 0.82) ** 2 - ((y - 151.45) / 0.25) ** 2)
    base *= 1.0 - 0.08 * chin_dip[..., None]

    # Razor-sharp 5-petal crimson lotus/flame forehead mark (hoa dien / huadian)
    huadian = np.zeros((size, size), dtype=np.float32)
    huadian_core = np.zeros((size, size), dtype=np.float32)
    petals = [
        (0.0, 2.05, 0.44, 0.0, 162.18),
        (29.0, 1.68, 0.35, 0.28, 162.08),
        (-29.0, 1.68, 0.35, -0.28, 162.08),
        (60.0, 1.15, 0.26, 0.50, 161.95),
        (-60.0, 1.15, 0.26, -0.50, 161.95),
    ]
    for deg, length, width, ox, oy in petals:
        rad = np.deg2rad(deg)
        dx = x - ox
        dy = y - oy
        s = dx * np.sin(rad) + dy * np.cos(rad)
        r = dx * np.cos(rad) - dy * np.sin(rad)
        t = np.clip(s / length, 0.0, 1.0)
        curve_bend = 0.14 * np.sign(deg) * (t ** 2.0) * width
        half_w = width * np.sin(np.pi * (t ** 0.72)) * (1.0 - 0.28 * t)
        in_len = smoothstep(-0.04, 0.06, s) * (1.0 - smoothstep(length - 0.06, length + 0.04, s))
        p_mask = (1.0 - smoothstep(half_w - 0.035, half_w + 0.035, np.abs(r - curve_bend))) * in_len
        huadian = np.maximum(huadian, p_mask)
        c_mask = (1.0 - smoothstep(half_w * 0.45, half_w * 0.85 + 0.02, np.abs(r - curve_bend))) * in_len * (1.0 - 0.55 * t)
        huadian_core = np.maximum(huadian_core, c_mask)

    drop = np.exp(-(x / 0.22) ** 2 - ((y - 161.78) / 0.26) ** 2)
    huadian = np.maximum(huadian, smoothstep(0.32, 0.62, drop))

    mark_outer = np.array([0.85, 0.19, 0.19], dtype=np.float32)
    mark_deep = np.array([0.62, 0.08, 0.11], dtype=np.float32)
    mark_col = mark_outer * (1.0 - 0.65 * huadian_core[..., None]) + mark_deep * (0.65 * huadian_core[..., None])
    base = base * (1.0 - 0.94 * huadian[..., None]) + mark_col * (0.94 * huadian[..., None])

    return np.dstack([np.clip(base, 0.0, 1.0), np.ones((size, size), dtype=np.float32)])


def _draw_tapered_stroke(draw, pts, w_start, w_mid, w_end, fill=255):
    """Draw a smooth calligraphy/embroidery stroke with variable width."""
    n = len(pts)
    for i in range(n - 1):
        t = i / max(1, n - 2)
        w = w_start * (1.0 - t) + w_end * t + w_mid * np.sin(np.pi * t)
        r = max(1.0, w * 0.5)
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=fill, width=max(2, int(round(w))))
        draw.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=fill)
    ex, ey = pts[-1]
    re = max(1.0, w_end * 0.5)
    draw.ellipse([ex - re, ey - re, ex + re, ey + re], fill=fill)


def _draw_cloud_motif(draw, cx, cy, r, flip=1, fill=255, stroke=6):
    """Draw a lush traditional Chinese auspicious cloud (xiangyun) with plump filled lobe + tail scroll."""
    # Main cloud head spiral (thicker calligraphy stroke)
    pts = []
    for k in range(32):
        t = k / 31.0
        ang = -0.25 * np.pi + t * 2.35 * np.pi
        rad = r * (0.92 - 0.68 * t)
        pts.append((cx + flip * rad * np.cos(ang), cy - rad * 0.85 * np.sin(ang)))
    _draw_tapered_stroke(draw, pts, stroke * 1.15, stroke * 0.6, stroke * 0.45, fill=fill)

    # Flowing cloud tail sweeping gracefully out
    tail = []
    for k in range(24):
        t = k / 23.0
        px = cx + flip * r * (0.42 - 2.15 * t)
        py = cy + r * (0.35 + 0.28 * np.sin(t * np.pi * 1.5) - 0.18 * t)
        tail.append((px, py))
    _draw_tapered_stroke(draw, tail, stroke * 1.0, stroke * 0.4, stroke * 0.35, fill=fill)

    # Secondary upper cloud lobe
    lobe = []
    for k in range(20):
        t = k / 19.0
        ang = 0.1 * np.pi + t * 1.45 * np.pi
        rad = r * 0.58 * (1.0 - 0.35 * t)
        lobe.append((cx - flip * r * 0.72 + flip * rad * np.cos(ang), cy - r * 0.18 - rad * np.sin(ang)))
    _draw_tapered_stroke(draw, lobe, stroke * 0.85, stroke * 0.4, stroke * 0.35, fill=fill)


def _draw_wave_hem(draw, x0, x1, y_base, amp, count, fill=255, stroke=6):
    """Draw rich stylized golden ocean waves along lower hem (y_base is near bottom of upright canvas)."""
    span = (x1 - x0) / count
    for i in range(count):
        cx = x0 + (i + 0.5) * span
        for layer, scale in enumerate([1.0, 0.72, 0.44]):
            r = span * 0.58 * scale
            pts = []
            for k in range(21):
                ang = np.pi + k / 20.0 * np.pi
                pts.append((cx + r * np.cos(ang), y_base + amp * (1.0 - scale) * 0.42 + r * 0.65 * np.sin(ang)))
            _draw_tapered_stroke(draw, pts, stroke * 0.6, stroke * (0.55 if layer == 0 else 0.32), stroke * 0.6, fill=fill)
        # Rising auspicious cloud crest above each wave valley
        _draw_cloud_motif(draw, cx + span * 0.22, y_base - amp * 0.92, span * 0.26, flip=1 if i % 2 == 0 else -1, fill=fill, stroke=stroke)


def _draw_rising_phoenix(draw, cx, cy, scale, fill=255):
    """Draw an upright ornate rising golden phoenix (y=0 is TOP/waist, y=h2 is BOTTOM/hem in upright coords)."""
    # Graceful S-curved body & neck rising UPWARD (smaller y = higher toward waist!)
    spine = []
    for k in range(44):
        t = k / 43.0
        # t=0 at lower body/tail base, t=1 at head near top
        px = cx + scale * (0.16 * np.sin(t * 2.0 * np.pi - 0.5) - 0.06 * (1.0 - t))
        py = cy + scale * (0.18 - 0.62 * t)
        spine.append((px, py))
    _draw_tapered_stroke(draw, spine, scale * 0.048, scale * 0.032, scale * 0.022, fill=fill)

    # Head, beak, and flowing crown crest plumes (at TOP of phoenix!)
    hx, hy = spine[-1]
    hr = scale * 0.044
    draw.ellipse([hx - hr, hy - hr * 0.85, hx + hr, hy + hr * 0.85], fill=fill)
    draw.polygon([
        (hx - hr * 0.6, hy - hr * 0.3),
        (hx - hr * 2.4, hy - hr * 0.7),
        (hx - hr * 0.6, hy + hr * 0.5),
    ], fill=fill)
    for j in range(3):
        crest = []
        for k in range(18):
            t = k / 17.0
            crest.append((
                hx + scale * (0.03 + (0.20 + 0.05 * j) * t),
                hy - scale * (0.02 + (0.10 - 0.03 * j) * np.sin(t * np.pi * 0.85) - 0.05 * j * t),
            ))
        _draw_tapered_stroke(draw, crest, scale * 0.018, scale * 0.010, scale * 0.008, fill=fill)
        ex, ey = crest[-1]
        draw.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=fill)

    # Lush outstretched filigree wings sweeping outward & upward
    wx, wy = spine[22]
    for side, spread, lift in [(-1, 0.44, 0.25), (1, 0.42, 0.29)]:
        for f in range(6):
            frac = f / 5.0
            wing = []
            for k in range(24):
                t = k / 23.0
                ang_lift = lift * (1.0 - 0.58 * frac)
                wing.append((
                    wx + side * scale * (0.03 + spread * (1.0 - 0.22 * frac) * (t ** 0.86)),
                    wy - scale * (ang_lift * np.sin(t * np.pi * 0.85) - 0.18 * frac * t),
                ))
            _draw_tapered_stroke(draw, wing, scale * (0.026 - 0.006 * frac), scale * 0.016, scale * 0.008, fill=fill)
            ex, ey = wing[-1]
            draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=fill)

    # Lush swirling tail plumes cascading gracefully DOWNWARD (larger y, staying well inside lower hem!)
    tx, ty = spine[4]
    for sx, bend, length in [(-0.34, 0.14, 0.34), (-0.17, 0.08, 0.40), (0.01, -0.04, 0.42), (0.18, -0.10, 0.38), (0.33, -0.16, 0.31)]:
        tail = []
        for k in range(26):
            t = k / 25.0
            tail.append((
                tx + scale * (sx * t + bend * np.sin(t * np.pi * 1.45)),
                ty + scale * (length * t - 0.05 * np.sin(t * np.pi * 1.8)),
            ))
        _draw_tapered_stroke(draw, tail, scale * 0.022, scale * 0.012, scale * 0.008, fill=fill)
        ex, ey = tail[-1]
        draw.ellipse([ex - scale * 0.024, ey - scale * 0.024, ex + scale * 0.024, ey + scale * 0.024], outline=fill, width=4)
        draw.ellipse([ex - scale * 0.010, ey - scale * 0.010, ex + scale * 0.010, ey + scale * 0.010], fill=fill)


def make_robe_texture(size=1024):
    """Generate 1024x1024 RGBA brocade & metallic-gold embroidery atlas.

    Remember: Godot UV.y = 0 maps to PNG row = 0 (TOP), UV.y = 1 maps to PNG row = size-1 (BOTTOM).
    Since skirt/sleeve meshes have v=0 at BOTTOM hem and v=1 at TOP waist/shoulder,
    each upright quadrant canvas (y=0 top/waist, y=h2 bottom/hem) is FLIPPED top-to-bottom
    when pasted so y=h2 (hem) lands at v=0 (top row of quadrant) and y=0 (waist) lands at v=1!
    """
    half = size // 2
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)

    # Subtle fine silk damask brocade weave
    u_tile = (xx % half) / half
    v_tile = (yy % half) / half
    lattice = np.abs(np.sin(u_tile * 18.0 * np.pi) * np.sin(v_tile * 18.0 * np.pi))
    scroll = 0.5 + 0.5 * np.cos((u_tile + v_tile) * 26.0 * np.pi) * np.cos((u_tile - v_tile) * 26.0 * np.pi)
    damask_hi = smoothstep(0.68, 0.94, 0.55 * lattice + 0.45 * scroll)

    s2 = size * 2
    h2 = half * 2
    gold_img = Image.new('L', (s2, s2), 0)
    red_img = Image.new('L', (s2, s2), 0)
    cream_img = Image.new('L', (s2, s2), 0)

    # --- Q1 (u in [0..0.5], v in [0..0.5]): Front Center Tabard Panel ---
    # Upright canvas: y=0 is WAIST (hidden behind bow), y=h2 is POINTED BOTTOM HEM!
    # Put the rising golden phoenix squarely in the open visible lower-mid tabard (y = 0.34..0.88)!
    q1_gold = Image.new('L', (h2, h2), 0)
    q1_red = Image.new('L', (h2, h2), 0)
    dq1g = ImageDraw.Draw(q1_gold)
    dq1r = ImageDraw.Draw(q1_red)
    _draw_rising_phoenix(dq1g, h2 * 0.50, h2 * 0.56, h2 * 0.58, fill=255)
    for cx, cy, rad, fl in [
        (0.22, 0.36, 0.075, 1), (0.78, 0.36, 0.075, -1),
        (0.20, 0.72, 0.085, 1), (0.80, 0.72, 0.085, -1),
    ]:
        _draw_cloud_motif(dq1g, h2 * cx, h2 * cy, h2 * rad, flip=fl, fill=240, stroke=7)
    for cx, cy, rad, fl in [(0.25, 0.54, 0.070, 1), (0.75, 0.54, 0.070, -1)]:
        _draw_cloud_motif(dq1r, h2 * cx, h2 * cy, h2 * rad, flip=fl, fill=215, stroke=9)
    _draw_wave_hem(dq1g, h2 * 0.08, h2 * 0.92, h2 * 0.93, h2 * 0.05, 4, fill=250, stroke=6)
    gold_img.paste(q1_gold.transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    red_img.paste(q1_red.transpose(Image.FLIP_TOP_BOTTOM), (0, 0))

    # --- Q2 (u in [0.5..1.0], v in [0..0.5]): Outer Navy Skirt Side & Back Panels ---
    q2_gold = Image.new('L', (h2, h2), 0)
    q2_red = Image.new('L', (h2, h2), 0)
    dq2g = ImageDraw.Draw(q2_gold)
    dq2r = ImageDraw.Draw(q2_red)
    _draw_wave_hem(dq2g, h2 * 0.02, h2 * 0.98, h2 * 0.89, h2 * 0.085, 5, fill=255, stroke=7)
    for i in range(5):
        cx = h2 * (0.10 + i * 0.20)
        _draw_cloud_motif(dq2g, cx, h2 * 0.70, h2 * 0.074, flip=1 if i % 2 == 0 else -1, fill=240, stroke=6)
        _draw_cloud_motif(dq2r, cx + h2 * 0.03, h2 * 0.78, h2 * 0.056, flip=-1 if i % 2 == 0 else 1, fill=195, stroke=8)
    for cx, cy in [(0.18, 0.50), (0.50, 0.46), (0.82, 0.50)]:
        _draw_cloud_motif(dq2g, h2 * cx, h2 * cy, h2 * 0.052, flip=1, fill=185, stroke=5)
    dq2g.line([(0, int(h2 * 0.96)), (h2, int(h2 * 0.96))], fill=255, width=10)
    dq2g.line([(0, int(h2 * 0.93)), (h2, int(h2 * 0.93))], fill=230, width=5)
    gold_img.paste(q2_gold.transpose(Image.FLIP_TOP_BOTTOM), (h2, 0))
    red_img.paste(q2_red.transpose(Image.FLIP_TOP_BOTTOM), (h2, 0))

    # --- Q3 (u in [0..0.5], v in [0.5..1.0]): Wide Sleeves & Upper Bodice ---
    # Deep navy sleeve fabric all the way to cuff, accented with lush golden & burnt-vermilion cloud filigree
    # (NO solid orange block! Matches reference image's refined navy-with-gold-and-vermilion embroidery!)
    q3_gold = Image.new('L', (h2, h2), 0)
    q3_red = Image.new('L', (h2, h2), 0)
    dq3g = ImageDraw.Draw(q3_gold)
    dq3r = ImageDraw.Draw(q3_red)
    dq3g.line([(0, int(h2 * 0.965)), (h2, int(h2 * 0.965))], fill=255, width=11)
    dq3g.line([(0, int(h2 * 0.935)), (h2, int(h2 * 0.935))], fill=235, width=5)
    dq3g.line([(0, int(h2 * 0.755)), (h2, int(h2 * 0.755))], fill=235, width=5)
    _draw_wave_hem(dq3g, h2 * 0.02, h2 * 0.98, h2 * 0.88, h2 * 0.070, 5, fill=255, stroke=7)
    for i in range(4):
        cx = h2 * (0.12 + i * 0.25)
        _draw_cloud_motif(dq3r, cx, h2 * 0.81, h2 * 0.078, flip=1 if i % 2 == 0 else -1, fill=210, stroke=11)
        _draw_cloud_motif(dq3g, cx, h2 * 0.81, h2 * 0.078, flip=1 if i % 2 == 0 else -1, fill=250, stroke=6)
        _draw_cloud_motif(dq3r, cx + h2 * 0.04, h2 * 0.65, h2 * 0.068, flip=-1 if i % 2 == 0 else 1, fill=195, stroke=9)
        _draw_cloud_motif(dq3g, cx + h2 * 0.04, h2 * 0.65, h2 * 0.068, flip=-1 if i % 2 == 0 else 1, fill=235, stroke=5)
    # Shoulder/collar filigree near top of Q3
    for i in range(4):
        cx = h2 * (0.14 + i * 0.24)
        _draw_cloud_motif(dq3r, cx + h2 * 0.02, h2 * 0.19, h2 * 0.060, flip=-1, fill=185, stroke=8)
        _draw_cloud_motif(dq3g, cx, h2 * 0.17, h2 * 0.070, flip=1 if i % 2 == 0 else -1, fill=245, stroke=6)
    gold_img.paste(q3_gold.transpose(Image.FLIP_TOP_BOTTOM), (0, h2))
    red_img.paste(q3_red.transpose(Image.FLIP_TOP_BOTTOM), (0, h2))

    # --- Q4 (u in [0.5..1.0], v in [0.5..1.0]): Ivory-Cream Underskirt & Inner Collar Damask ---
    q4_cream = Image.new('L', (h2, h2), 0)
    dq4c = ImageDraw.Draw(q4_cream)
    for row_i in range(4):
        for col_i in range(4):
            cx = h2 * ((col_i + 0.5 + 0.25 * (row_i % 2)) / 4.0)
            cy = h2 * ((row_i + 0.5) / 4.0)
            _draw_cloud_motif(dq4c, cx, cy, h2 * 0.082, flip=1 if (row_i + col_i) % 2 == 0 else -1, fill=200, stroke=7)
    cream_img.paste(q4_cream.transpose(Image.FLIP_TOP_BOTTOM), (h2, h2))

    gold_arr = np.asarray(gold_img.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255.0
    red_arr = np.asarray(red_img.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255.0
    cream_arr = np.asarray(cream_img.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255.0

    is_q4 = (xx >= half) & (yy >= half)
    verm = np.array([0.82, 0.30, 0.15], dtype=np.float32)
    gold_col = np.array([0.97, 0.80, 0.38], dtype=np.float32)
    champagne = np.array([0.82, 0.76, 0.64], dtype=np.float32)

    r_w = red_arr * (1.0 - gold_arr)
    g_w = gold_arr
    c_w = np.where(is_q4, cream_arr * 0.30, 0.0)

    total_a = np.clip(g_w + r_w * 0.88 + c_w, 0.0, 1.0)
    denom = np.maximum(total_a, 1e-4)
    emb_col = (
        gold_col * g_w[..., None]
        + verm * (r_w * 0.88)[..., None]
        + champagne * c_w[..., None]
    ) / denom[..., None]
    fallback = np.where(is_q4[..., None], champagne, gold_col)
    emb_col = np.where((total_a > 0.01)[..., None], emb_col, fallback)

    navy_damask = np.where((~is_q4) & (total_a < 0.05), damask_hi * 0.09, 0.0)
    navy_sheen = np.array([0.24, 0.34, 0.56], dtype=np.float32)
    final_a = np.clip(total_a + navy_damask, 0.0, 1.0)
    final_rgb = np.where(
        (total_a >= 0.05)[..., None],
        emb_col,
        np.where(is_q4[..., None], champagne, navy_sheen),
    )

    return np.dstack([np.clip(final_rgb, 0.0, 1.0), final_a])


def build_textures():
    logs = ROOT / 'logs'
    logs.mkdir(exist_ok=True)
    face = make_face_texture(1024)
    robe = make_robe_texture(1024)
    face_path = logs / 'xian-face.png'
    robe_path = logs / 'xian-robe.png'
    Image.fromarray(np.rint(face * 255).astype(np.uint8)).save(face_path)
    Image.fromarray(np.rint(robe * 255).astype(np.uint8)).save(robe_path)
    print('XIAN_TEX_OK', face_path, robe_path)


if __name__ == '__main__':
    build_textures()
