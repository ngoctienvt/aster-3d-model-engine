"""Layered 1254x1254 ink-wash face compositor.

Composites: skin -> blush/makeup -> nose -> mouth -> eyes (with iris recolor) -> brows -> age -> marks.
Outputs logs/faces/<id>-open.png and logs/faces/<id>-closed.png.
"""
from pathlib import Path
import json
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

from ink_head import SECTION, FACE_PX, FACE_MID, CHIN_PX, CM_PX, SKIN
from ink_tex import canonical, fill, warp, stroke
from ink_catalog import SKIN_TONES, IRIS_COLORS, TIERS, EYES, BROWS, NOSES, MOUTHS, MARKS
from shape import rgb, smooth

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'art/ink'
LAYERS = ART / 'layers'
OUT = ROOT / 'logs/faces'

# Default closed-eye lash and crease curves on the canonical 1254x1254 grid (left eye; mirrored for right).
DEFAULT_LASH = {
    'hole': (414, 586, 170, 80),
    'lash': [(536, 622), (495, 636), (440, 641), (380, 630), (325, 603), (276, 566)],
    'lash_w': [1.2, 3.8, 5.6, 6.6, 5.0, 0.5],
    'crease': [(520, 582), (450, 566), (380, 566), (330, 574)],
    'crease_w': [0.5, 1.6, 1.8, 0.6],
}

# Per-eye-style lash curve overrides (for male, fierce, narrow, round, etc.).
EYE_LASH_CURVES = {
    'hanh': DEFAULT_LASH,
    'phuong': {
        'hole': (414, 584, 175, 82),
        'lash': [(536, 628), (492, 636), (436, 634), (374, 616), (318, 584), (266, 548)],
        'lash_w': [1.2, 3.8, 5.8, 6.8, 5.2, 0.6],
        'crease': [(520, 582), (450, 564), (380, 560), (326, 564)],
        'crease_w': [0.5, 1.6, 1.8, 0.6],
    },
    'tron': {
        'hole': (418, 586, 175, 92),
        'lash': [(538, 624), (494, 644), (438, 650), (378, 638), (324, 610), (278, 576)],
        'lash_w': [1.2, 4.0, 6.0, 6.8, 5.0, 0.6],
        'crease': [(520, 574), (450, 554), (380, 554), (328, 566)],
        'crease_w': [0.5, 1.6, 1.8, 0.6],
    },
    'dao-hoa': {
        'hole': (414, 586, 172, 82),
        'lash': [(536, 620), (492, 630), (436, 634), (378, 626), (322, 608), (274, 586)],
        'lash_w': [1.2, 3.6, 5.4, 6.2, 4.8, 0.6],
        'crease': [(520, 580), (450, 564), (380, 564), (330, 576)],
        'crease_w': [0.5, 1.5, 1.7, 0.5],
    },
    'lanh': {
        'hole': (414, 586, 172, 74),
        'lash': [(536, 616), (492, 624), (438, 626), (378, 616), (322, 594), (272, 566)],
        'lash_w': [1.0, 3.2, 4.8, 5.6, 4.2, 0.5],
        'crease': [(520, 584), (450, 572), (380, 570), (330, 576)],
        'crease_w': [0.4, 1.3, 1.5, 0.5],
    },
    'm-kiem': {
        'hole': (418, 586, 168, 70),
        'lash': [(532, 612), (488, 618), (436, 618), (380, 608), (328, 590), (282, 568)],
        'lash_w': [1.0, 2.8, 4.0, 4.6, 3.4, 0.5],
        'crease': [(516, 582), (448, 572), (382, 570), (336, 576)],
        'crease_w': [0.4, 1.1, 1.2, 0.4],
    },
    'm-phuong': {
        'hole': (418, 586, 168, 72),
        'lash': [(532, 616), (488, 622), (436, 620), (378, 608), (324, 588), (278, 562)],
        'lash_w': [1.0, 3.0, 4.2, 4.8, 3.6, 0.5],
        'crease': [(518, 582), (448, 570), (382, 568), (334, 574)],
        'crease_w': [0.4, 1.2, 1.3, 0.4],
    },
    'm-hien': {
        'hole': (418, 586, 168, 78),
        'lash': [(532, 618), (488, 628), (436, 630), (380, 622), (328, 604), (284, 582)],
        'lash_w': [1.0, 2.8, 4.0, 4.4, 3.4, 0.5],
        'crease': [(518, 580), (448, 568), (382, 568), (336, 576)],
        'crease_w': [0.4, 1.2, 1.3, 0.4],
    },
    'm-sau': {
        'hole': (418, 586, 170, 74),
        'lash': [(532, 614), (488, 620), (436, 620), (380, 612), (328, 594), (282, 572)],
        'lash_w': [1.0, 3.0, 4.2, 4.8, 3.6, 0.5],
        'crease': [(518, 578), (448, 564), (382, 562), (334, 570)],
        'crease_w': [0.5, 1.5, 1.6, 0.5],
    },
    'm-du': {
        'hole': (418, 586, 170, 74),
        'lash': [(532, 618), (488, 622), (436, 618), (380, 606), (328, 586), (282, 560)],
        'lash_w': [1.2, 3.2, 4.4, 5.0, 3.8, 0.5],
        'crease': [(518, 582), (448, 568), (382, 564), (334, 570)],
        'crease_w': [0.5, 1.4, 1.5, 0.5],
    },
}

# Region masks (y0, y1, x0, x1, feather) on canonical 1254x1254 grid for layer extraction.
REGIONS = {
    'eyes': {'boxes': [(495, 675, 255, 565), (495, 675, 699, 1009)], 'feather': 22},
    'brows': {'boxes': [(415, 540, 240, 575), (415, 540, 689, 1024)], 'feather': 18},
    'nose': {'boxes': [(620, 865, 535, 729)], 'feather': 24},
    'mouth': {'boxes': [(845, 1015, 490, 774)], 'feather': 24},
    'scar': {'boxes': [(260, 1140, 220, 1044)], 'feather': 14},
}


def _load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGB')).astype(float) / 255.0


def _load_rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGBA')).astype(float) / 255.0


def _save_rgba(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA').save(path)


def _save_gray(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype('uint8'), 'L').save(path)


def _region_mask(category: str) -> np.ndarray:
    cfg = REGIONS[category]
    m = np.zeros((FACE_PX, FACE_PX), float)
    for y0, y1, x0, x1 in cfg['boxes']:
        m[y0:y1, x0:x1] = 1.0
    if cfg['feather'] > 0:
        m = nd.gaussian_filter(m, cfg['feather'])
        m = np.clip(m / max(m.max(), 1e-6), 0, 1)
    return m


def _prepare_canonical(path: Path, relax_brows: bool = False) -> np.ndarray:
    """Align a 1024x1024 reference face onto the 1254x1254 canonical grid, normalize skin, fill jaw."""
    img, sx, sy = canonical(_load_rgb(path))
    y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
    if relax_brows:
        u = np.abs(x - FACE_MID)
        lift = np.interp(u, [55, 75, 130, 250, 350, 400], [0, 30, 22, 0, -12, 0]) * np.exp(-((y - 500) / 62) ** 4)
        img = np.stack([nd.map_coordinates(img[..., i], [y + lift, x], order=1, mode='nearest') for i in range(3)], -1)
    gain = rgb(SKIN) / np.median(img[260:400, 560:700].reshape(-1, 3), 0)
    img = np.clip(img * gain, 0, 1)
    drawn = np.interp(sy, [540, 600, 700, 780, 820, 940, 1040, 1150, 1200, 1211],
                      [432, 424, 386, 366, 350, 298, 214, 66, 2, 0])
    low = sy > 540
    img = fill(img, low & (np.abs(sx - 629) > drawn))
    return img


def _extract_iris_mask(img: np.ndarray) -> np.ndarray:
    """Detect colored iris pixels inside the two eye boxes (excluding dark pupil and white sclera)."""
    y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
    mask = np.zeros((FACE_PX, FACE_PX), float)
    lum = 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]
    sat = (img.max(-1) - img.min(-1)) / np.maximum(img.max(-1), 1e-4)
    for cx in (446, 2 * FACE_MID - 446):
        r = np.hypot((x - cx) / 58.0, (y - 588) / 58.0)
        in_ring = (r < 1.0) & (r > 0.28)
        # Colored iris pixels: medium brightness (not black pupil/lash, not white sclera/catchlight)
        # or noticeably saturated compared to skin/sclera.
        iris = in_ring & (lum > 0.10) & (lum < 0.72) & ((sat > 0.16) | (lum < 0.48))
        # Exclude bright white specular highlights.
        iris &= ~((lum > 0.78) & (sat < 0.18))
        mask = np.maximum(mask, iris.astype(float))
    mask = nd.gaussian_filter(mask, 1.5)
    return np.clip(mask, 0, 1)


def extract_base() -> None:
    """Extract Luc Thanh Ha's canonical base skin and Wave-1 default layers from art/ink/face-anime.png."""
    img = _prepare_canonical(ART / 'face-anime.png', relax_brows=True)

    # Save full canonical Luc Thanh Ha reference for skin-clean derivation.
    skin_clean = img.copy()
    hole = np.zeros((FACE_PX, FACE_PX), bool)
    for cat in ('eyes', 'brows', 'nose', 'mouth'):
        for y0, y1, x0, x1 in REGIONS[cat]['boxes']:
            hole[y0 + 18:y1 - 18, x0 + 18:x1 - 18] = True
    skin_clean = fill(skin_clean, hole, steps=(48, 24, 12, 6, 3))
    _save_rgba(np.dstack([skin_clean, np.ones((FACE_PX, FACE_PX))]), LAYERS / 'skin/female-base.png')

    # Save default Luc Thanh Ha feature layers with clean alpha masks.
    defaults = [
        ('eyes', 'hanh'),
        ('brows', 'la-lieu'),
        ('nose', 'nho'),
        ('mouth', 'cuoi-nhe'),
    ]
    for cat, lid in defaults:
        m = _region_mask(cat)
        _save_rgba(np.dstack([img, m]), LAYERS / f'{cat}/{lid}.png')
    _save_gray(_extract_iris_mask(img), LAYERS / 'eyes/hanh-iris.png')
    print(f'Extracted base skin and default layers into {LAYERS}')


def extract_layer(category: str, layer_id: str, image_path: Path, base_path: Path | None = None,
                  relax_brows: bool = False, diff_mode: bool = False) -> None:
    """Align an edited face image and extract one feature layer (or diff scar) to art/ink/layers/."""
    img = _prepare_canonical(image_path, relax_brows=relax_brows)
    if diff_mode:
        base = _prepare_canonical(base_path or (ART / 'face-anime.png'), relax_brows=relax_brows)
        diff = np.linalg.norm(img - base, axis=-1)
        m = smooth((diff - 0.06) / 0.14) * _region_mask('scar')
        m = nd.gaussian_filter(m, 2.0)
        _save_rgba(np.dstack([img, m]), LAYERS / f'{category}/{layer_id}.png')
    else:
        m = _region_mask(category)
        _save_rgba(np.dstack([img, m]), LAYERS / f'{category}/{layer_id}.png')
        if category == 'eyes':
            _save_gray(_extract_iris_mask(img), LAYERS / f'eyes/{layer_id}-iris.png')
    print(f'Saved layer {category}/{layer_id} -> {LAYERS / category / (layer_id + ".png")}')


def _alpha_over(dst: np.ndarray, src_rgba: np.ndarray, opacity: float = 1.0) -> np.ndarray:
    a = np.clip(src_rgba[..., 3:4] * opacity, 0, 1)
    return dst * (1.0 - a) + src_rgba[..., :3] * a


def _recolor_iris(eye_rgb: np.ndarray, iris_mask: np.ndarray, target_hex: str) -> np.ndarray:
    """Shift iris hue/value cleanly while preserving catchlights and dark limbal ring."""
    if target_hex == 'ho-phach' or target_hex is None:
        return eye_rgb
    target = rgb(IRIS_COLORS[target_hex])
    lum = (0.299 * eye_rgb[..., 0] + 0.587 * eye_rgb[..., 1] + 0.114 * eye_rgb[..., 2])[..., None]
    # Normalize luminance around default amber iris mean (~0.36) so darker/lighter targets read accurately.
    shaded = np.clip(target[None, None, :] * (lum / 0.36), 0, 1)
    # Preserve crisp white catchlights inside iris.
    bright = smooth((lum[..., 0] - 0.68) / 0.15)[..., None]
    recolored = shaded * (1.0 - bright) + eye_rgb * bright
    m = iris_mask[..., None]
    return eye_rgb * (1.0 - m) + recolored * m


def _apply_age(img: np.ndarray, age: int) -> np.ndarray:
    """Layer age cues (0=youth/blush, 1=adult, 2=middle-aged nasolabial/under-eye, 3=elder wrinkles)."""
    if age <= 1:
        if age == 0:
            # Youthful soft rosy cheeks.
            y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
            blush = np.zeros((FACE_PX, FACE_PX), float)
            for cx in (400, 2 * FACE_MID - 400):
                blush = np.maximum(blush, np.exp(-((x - cx) / 115) ** 2 - ((y - 725) / 70) ** 2))
            img = img * (1 - 0.14 * blush[..., None]) + rgb('f2948c') * (0.14 * blush[..., None])
        return img
    shade = rgb('7d5444')
    w = np.zeros((FACE_PX, FACE_PX), float)
    for m in (1, -1):
        mx = lambda v: v if m == 1 else 2 * FACE_MID - v
        # Nasolabial folds
        w = np.maximum(w, 0.35 * stroke(FACE_PX, [(mx(558), 790), (mx(524), 850), (mx(505), 915)], [0.6, 2.2, 0.8]))
        # Subtle under-eye bags
        w = np.maximum(w, 0.28 * stroke(FACE_PX, [(mx(515), 656), (mx(446), 668), (mx(370), 654)], [0.5, 1.8, 0.5]))
        if age >= 3:
            # Deeper nasolabial + crow's feet + forehead lines + hollow cheeks
            w = np.maximum(w, 0.55 * stroke(FACE_PX, [(mx(558), 788), (mx(518), 855), (mx(492), 935)], [0.8, 2.8, 1.0]))
            w = np.maximum(w, 0.45 * stroke(FACE_PX, [(mx(310), 598), (mx(272), 590), (mx(248), 584)], [0.5, 1.6, 0.4]))
            w = np.maximum(w, 0.40 * stroke(FACE_PX, [(mx(312), 612), (mx(272), 618), (mx(252), 626)], [0.5, 1.5, 0.4]))
            w = np.maximum(w, 0.38 * stroke(FACE_PX, [(mx(548), 940), (mx(528), 980)], [0.5, 1.6]))
    if age >= 3:
        for fy in (360, 395, 428):
            w = np.maximum(w, 0.36 * stroke(FACE_PX, [(430, fy + 6), (FACE_MID, fy), (834, fy + 6)], [0.5, 1.9, 0.5]))
    w = nd.gaussian_filter(w, 1.6)
    return img * (1 - w[..., None]) + shade * w[..., None]


def _draw_mark(img: np.ndarray, mark) -> np.ndarray:
    """Apply a single 2D mark (string id or dict with id, side, x, y, size, color, opacity)."""
    if isinstance(mark, str):
        spec = {'id': mark}
    else:
        spec = dict(mark)
    mid = spec['id']
    side = spec.get('side', 'left')
    s = 1 if side == 'left' else -1
    mx = lambda v: v if s == 1 else 2 * FACE_MID - v
    opacity = float(spec.get('opacity', 1.0))

    # Skip 3D facewear marks (handled as meshes).
    if mid in ('bit-mat', 'khan-che', 'mat-na-go', 'mat-na-ban', 'non-la', 'man-che'):
        return img

    # Check if an extracted image layer exists first.
    layer_file = LAYERS / 'marks' / f'{mid}.png'
    if layer_file.exists():
        rgba = _load_rgba(layer_file)
        if side == 'right':
            rgba = rgba[:, ::-1]
        elif side == 'both':
            img = _alpha_over(img, rgba, opacity)
            rgba = rgba[:, ::-1]
        if 'color' in spec:
            tint = rgb(spec['color'])
            rgba[..., :3] = tint[None, None, :]
        return _alpha_over(img, rgba, opacity)

    # Procedural marks: moles, freckles, scars, makeup, tattoos, skin cues.
    y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
    def dot(cx, cy, r, col_hex, alpha=0.88):
        nonlocal img
        d = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (r ** 2)) ** 1.6) * alpha * opacity
        img = img * (1 - d[..., None]) + rgb(col_hex) * d[..., None]

    if mid == 'ruoi-mat':
        dot(spec.get('x', mx(390)), spec.get('y', 658), spec.get('size', 6.0), '3b241e')
    elif mid == 'ruoi-moi':
        dot(spec.get('x', mx(520)), spec.get('y', 936), spec.get('size', 6.0), '3b241e')
    elif mid == 'ruoi-ma':
        dot(spec.get('x', mx(430)), spec.get('y', 755), spec.get('size', 6.5), '3b241e')
    elif mid == 'ruoi-tran':
        dot(spec.get('x', mx(540)), spec.get('y', 420), spec.get('size', 6.0), '3b241e')
    elif mid == 'ruoi-cam':
        dot(spec.get('x', mx(595)), spec.get('y', 1055), spec.get('size', 6.0), '3b241e')
    elif mid == 'ruoi-co':
        dot(spec.get('x', mx(560)), spec.get('y', 1135), spec.get('size', 6.5), '3b241e')
    elif mid == 'tan-nhang':
        rng = np.random.default_rng(17)
        for cx_base in (435, 2 * FACE_MID - 435):
            for _ in range(18):
                fx = cx_base + rng.uniform(-95, 95)
                fy = 710 + rng.uniform(-45, 55)
                dot(fx, fy, rng.uniform(3.0, 5.2), '9c6648', 0.42)
        for _ in range(8):
            dot(FACE_MID + rng.uniform(-48, 48), 700 + rng.uniform(-25, 25), rng.uniform(2.8, 4.5), '9c6648', 0.35)
    elif mid == 'nep-tran':
        w = np.zeros((FACE_PX, FACE_PX), float)
        for fy in (365, 400, 434):
            w = np.maximum(w, 0.42 * stroke(FACE_PX, [(430, fy + 5), (FACE_MID, fy), (834, fy + 5)], [0.6, 2.2, 0.6]))
        w = nd.gaussian_filter(w, 1.4) * opacity
        img = img * (1 - w[..., None]) + rgb('7a5242') * w[..., None]
    elif mid == 'bot-do':
        cx, cy = mx(330), 475
        m = np.exp(-((x - cx) / 52) ** 2 - ((y - cy) / 42) ** 2) * 0.48 * opacity
        img = img * (1 - m[..., None]) + rgb('9e3838') * m[..., None]
    elif mid == 'quang-tham':
        for cx in (446, 2 * FACE_MID - 446):
            m = np.exp(-((x - cx) / 105) ** 2 - ((y - 648) / 30) ** 2) * 0.42 * opacity
            img = img * (1 - m[..., None]) + rgb('5e4b5c') * m[..., None]
    elif mid == 'tai-nhot':
        lum = (0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2])[..., None]
        img = img * (1 - 0.35 * opacity) + (lum * 0.96 + np.array([0.0, 0.01, 0.02])) * (0.35 * opacity)
    elif mid == 'chu-sa':
        dot(FACE_MID, 472, spec.get('size', 11.0), spec.get('color', 'b82424'), 0.92)
    elif mid == 'hoa-dien':
        col = spec.get('color', '2f828a')
        # Three-petal lotus forehead mark (huadian)
        m = np.zeros((FACE_PX, FACE_PX), float)
        m = np.maximum(m, stroke(FACE_PX, [(FACE_MID, 442), (FACE_MID, 466), (FACE_MID, 492)], [1.2, 7.5, 1.2]))
        for d in (-1, 1):
            m = np.maximum(m, stroke(FACE_PX, [(FACE_MID + d * 24, 462), (FACE_MID + d * 12, 476), (FACE_MID, 488)], [1.0, 5.0, 1.0]))
        m = np.clip(m * opacity, 0, 1)
        img = img * (1 - m[..., None]) + rgb(col) * m[..., None]
    elif mid == 'ke-mat-do':
        col = spec.get('color', 'a82228')
        m = np.zeros((FACE_PX, FACE_PX), float)
        for d in (1, -1):
            dx = lambda v: v if d == 1 else 2 * FACE_MID - v
            m = np.maximum(m, stroke(FACE_PX, [(dx(350), 595), (dx(305), 576), (dx(258), 550)], [2.0, 6.5, 1.5]))
        m = nd.gaussian_filter(m, 2.2) * 0.65 * opacity
        img = img * (1 - m[..., None]) + rgb(col) * m[..., None]
    elif mid == 'dang-huyet':
        col = spec.get('color', '8f1d24')
        m = stroke(FACE_PX, [(mx(320), 690), (mx(365), 735), (mx(345), 785), (mx(395), 835), (mx(385), 890)], [1.2, 3.6, 3.0, 2.6, 1.0])
        m = np.maximum(m, stroke(FACE_PX, [(mx(355), 730), (mx(405), 748), (mx(435), 740)], [1.0, 2.4, 0.8]))
        m = np.maximum(m, stroke(FACE_PX, [(mx(360), 795), (mx(315), 820)], [1.0, 2.0]))
        m = np.clip(m * 0.85 * opacity, 0, 1)
        img = img * (1 - m[..., None]) + rgb(col) * m[..., None]
    elif mid in ('seo-mat', 'seo-ma', 'seo-may', 'seo-moi', 'seo-chu-thap', 'seo-co', 'seo-khau'):
        # Clean procedural scar fallback (deep pale-pink groove + darker rim).
        paths = {
            'seo-mat': [(mx(425), 460), (mx(432), 545), (mx(438), 640), (mx(445), 725)],
            'seo-ma': [(mx(330), 690), (mx(415), 745), (mx(495), 815)],
            'seo-may': [(mx(330), 448), (mx(342), 495), (mx(352), 542)],
            'seo-moi': [(mx(515), 882), (mx(522), 926), (mx(530), 968)],
            'seo-chu-thap': [(mx(385), 710), (mx(445), 775)],
            'seo-co': [(mx(510), 1095), (mx(580), 1125), (mx(645), 1140)],
            'seo-khau': [(mx(340), 715), (mx(415), 755), (mx(475), 795)],
        }[mid]
        widths = [1.0, 4.2, 4.2, 1.0] if len(paths) == 4 else ([1.0, 4.0, 1.0] if len(paths) == 3 else [1.0, 3.8])
        core = stroke(FACE_PX, paths, widths)
        if mid == 'seo-chu-thap':
            core = np.maximum(core, stroke(FACE_PX, [(mx(445), 710), (mx(385), 775)], [1.0, 3.8]))
        rim = nd.gaussian_filter(core, 3.2)
        img = img * (1 - 0.35 * rim[..., None] * opacity) + rgb('8a4b44') * (0.35 * rim[..., None] * opacity)
        img = img * (1 - 0.55 * core[..., None] * opacity) + rgb('d6a496') * (0.55 * core[..., None] * opacity)
    elif mid in ('bong-nua-mat', 'ran-da', 'ngu-hanh', 'long-van', 'phu-chu', 'le-den'):
        # Additional Wave-2 procedural marks.
        if mid == 'le-den':
            m = np.zeros((FACE_PX, FACE_PX), float)
            for d in (1, -1):
                dx = lambda v: v if d == 1 else 2 * FACE_MID - v
                m = np.maximum(m, stroke(FACE_PX, [(dx(435), 640), (dx(430), 710), (dx(428), 790)], [2.8, 3.6, 1.2]))
            img = img * (1 - 0.85 * m[..., None] * opacity) + rgb('1c161a') * (0.85 * m[..., None] * opacity)
        elif mid == 'bong-nua-mat':
            m = np.exp(-((x - mx(370)) / 120) ** 2 - ((y - 680) / 180) ** 2) * 0.45 * opacity
            img = img * (1 - m[..., None]) + rgb('94554d') * m[..., None]
        elif mid == 'ran-da':
            m = stroke(FACE_PX, [(mx(320), 660), (mx(370), 720), (mx(420), 760), (mx(450), 820)], [1.0, 2.2, 1.8, 0.8])
            m = np.maximum(m, stroke(FACE_PX, [(mx(370), 720), (mx(340), 790)], [1.2, 0.8]))
            img = img * (1 - 0.55 * m[..., None] * opacity) + rgb('4c3a3a') * (0.55 * m[..., None] * opacity)
        else:
            col = spec.get('color', '9e2a2a' if mid == 'phu-chu' else '2c5d8c')
            m = stroke(FACE_PX, [(FACE_MID, 430), (FACE_MID, 495)], [2.4, 2.4])
            m = np.maximum(m, stroke(FACE_PX, [(FACE_MID - 24, 455), (FACE_MID + 24, 455)], [2.0, 2.0]))
            m = np.maximum(m, stroke(FACE_PX, [(FACE_MID - 18, 478), (FACE_MID + 18, 478)], [1.8, 1.8]))
            img = img * (1 - 0.85 * m[..., None] * opacity) + rgb(col) * (0.85 * m[..., None] * opacity)
    else:
        raise ValueError(f'Unknown mark id: {mid}')
    return img


def _build_closed(img: np.ndarray, eye_id: str) -> np.ndarray:
    """Compute closed-eye face from open face using per-eye lash and crease curves."""
    cfg = EYE_LASH_CURVES.get(eye_id, DEFAULT_LASH)
    y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
    hx, hy, hr_x, hr_y = cfg['hole']
    hole = np.zeros((FACE_PX, FACE_PX), bool)
    lash = np.zeros((FACE_PX, FACE_PX), float)
    crease = np.zeros((FACE_PX, FACE_PX), float)
    for m in (1, -1):
        mx = lambda v: v if m == 1 else 2 * FACE_MID - v
        hole |= ((x - mx(hx)) / hr_x) ** 4 + ((y - hy) / hr_y) ** 4 < 1
        lash = np.maximum(lash, stroke(FACE_PX, [(mx(a), b) for a, b in cfg['lash']], cfg['lash_w']))
        crease = np.maximum(crease, stroke(FACE_PX, [(mx(a), b) for a, b in cfg['crease']], cfg['crease_w']))
    closed = fill(img.copy(), hole)
    closed = closed * (1 - 0.32 * crease[..., None])
    closed = closed * (1 - lash[..., None]) + rgb('201715') * lash[..., None]
    return closed


def _face_alpha() -> np.ndarray:
    y, x = np.mgrid[0:FACE_PX, 0:FACE_PX].astype(float)
    cm = 149.0 + (CHIN_PX - y) * CM_PX
    half = SECTION(np.clip(cm, 149.0, 173.3))[..., 0]
    inside = half - np.abs(x - FACE_MID) * CM_PX
    sy = 1211.0 + (y - CHIN_PX) / 0.962
    low = sy > 540
    alpha = smooth(inside / 0.8) * smooth((cm - 148.9) / 0.5)
    return np.where(low, alpha, smooth(inside / 1.4))


def skin_tint_for(skin_id: str) -> list[float]:
    """RGB multiplier relative to default 'nga' (f8dcc9) so ink-skin matches face."""
    if skin_id not in SKIN_TONES:
        raise ValueError(f'Unknown skin tone: {skin_id}')
    mult = rgb(SKIN_TONES[skin_id]) / rgb(SKIN)
    return [round(float(c), 4) for c in mult]


def mix_face(recipe: dict, out_dir: Path | None = None) -> tuple[Path, Path]:
    """Composite open and closed face PNGs for a recipe dict."""
    cid = recipe['id']
    face = recipe['face']
    tier = recipe.get('tier', 'hero')
    size = TIERS.get(tier, TIERS['hero'])['face_size']

    # Validate IDs strictly.
    eye_id = face['eyes']
    brow_id = face['brows']
    nose_id = face['nose']
    mouth_id = face['mouth']
    skin_id = face.get('skin', 'nga')
    iris_id = face.get('iris', 'ho-phach')
    age = int(face.get('age', 1))
    marks = face.get('marks', [])

    if eye_id not in EYES:
        raise ValueError(f'Unknown eyes: {eye_id}')
    if brow_id not in BROWS:
        raise ValueError(f'Unknown brows: {brow_id}')
    if nose_id not in NOSES:
        raise ValueError(f'Unknown nose: {nose_id}')
    if mouth_id not in MOUTHS:
        raise ValueError(f'Unknown mouth: {mouth_id}')
    if skin_id not in SKIN_TONES:
        raise ValueError(f'Unknown skin: {skin_id}')
    if iris_id not in IRIS_COLORS:
        raise ValueError(f'Unknown iris: {iris_id}')

    # Fast exact path: if recipe uses the exact Luc Thanh Ha face with no marks/tint/age change,
    # ensure pixel-faithful parity with art/ink/face-anime.png.
    base_skin_file = LAYERS / 'skin/female-base.png'
    if not base_skin_file.exists():
        extract_base()

    # Start with base skin (male base if male eyes and male-base exists, else female-base).
    male_base = LAYERS / 'skin/male-base.png'
    if eye_id.startswith('m-') and male_base.exists():
        img = _load_rgba(male_base)[..., :3]
    else:
        img = _load_rgba(base_skin_file)[..., :3]

    # Composite layers in strict order: nose -> mouth -> eyes -> brows.
    for cat, lid in (('nose', nose_id), ('mouth', mouth_id), ('eyes', eye_id), ('brows', brow_id)):
        p = LAYERS / f'{cat}/{lid}.png'
        if not p.exists():
            raise FileNotFoundError(f'Missing face layer: {p}')
        layer = _load_rgba(p)
        if cat == 'eyes':
            iris_file = LAYERS / f'eyes/{lid}-iris.png'
            if iris_file.exists() and iris_id != 'ho-phach':
                imask = np.asarray(Image.open(iris_file).convert('L')).astype(float) / 255.0
                layer[..., :3] = _recolor_iris(layer[..., :3], imask, iris_id)
        img = _alpha_over(img, layer)

    # Apply skin tone multiplier.
    tint = np.array(skin_tint_for(skin_id), float)
    if not np.allclose(tint, 1.0):
        img = np.clip(img * tint[None, None, :], 0, 1)

    # Apply age cues.
    img = _apply_age(img, age)

    # Apply 2D marks.
    for mark in marks:
        img = _draw_mark(img, mark)

    closed = _build_closed(img, eye_id)
    alpha = _face_alpha()
    dest = out_dir or OUT
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for suffix, pic in (('open', img), ('closed', closed)):
        pic = warp(pic)
        rgba = np.dstack([pic, alpha]).clip(0, 1)
        out_path = dest / f'{cid}-{suffix}.png'
        Image.fromarray((rgba * 255 + 0.5).astype('uint8'), 'RGBA').resize((size, size), Image.LANCZOS).save(out_path)
        paths.append(out_path)
    return paths[0], paths[1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('recipe', nargs='?', help='Path to recipes/ink/<id>.json')
    ap.add_argument('--extract-base', action='store_true', help='Extract default Luc Thanh Ha layers')
    ap.add_argument('--extract-layer', nargs=3, metavar=('CATEGORY', 'ID', 'IMAGE'),
                    help='Extract a single layer from an edited face image')
    ap.add_argument('--diff', action='store_true', help='Extract by diffing against base image (for scars)')
    ap.add_argument('--base', type=Path, help='Base image for --diff mode')
    ap.add_argument('--out-dir', type=Path, default=None)
    args = ap.parse_args()

    if args.extract_base:
        extract_base()
        return
    if args.extract_layer:
        cat, lid, img_p = args.extract_layer
        extract_layer(cat, lid, Path(img_p), base_path=args.base, diff_mode=args.diff)
        return
    if not args.recipe:
        ap.error('Provide a recipe path or --extract-base / --extract-layer')
    recipe = json.loads(Path(args.recipe).read_text(encoding='utf-8'))
    p_open, p_closed = mix_face(recipe, args.out_dir)
    print(f'MIX_OK {recipe["id"]} open={p_open} closed={p_closed} skin_tint={skin_tint_for(recipe["face"].get("skin", "nga"))}')


if __name__ == '__main__':
    main()
