"""Shared HairDeck material contract, validation, presets, and deterministic strand texture map.

Both forge/anime-design.py and characters/van-tuoc/build-model.py share this module.
All presets default to colorMode='source' so character-specific palettes stay in recipes, not presets.
"""
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STRAND_MAP = ROOT / 'models' / 'hair-strand.png'
VERSION = 1
COLOR_MODES = ('source', 'dye', 'gradient')
HEX_RE = re.compile(r'^#[0-9a-fA-F]{6}$')

FLOAT_FIELDS = (
    'tipStart',
    'strandDetail',
    'specularStrength',
    'specularWidth',
    'rimStrength',
    'occlusion',
    'transmission',
)
COLOR_FIELDS = ('rootColor', 'baseColor', 'tipColor')
ALL_FIELDS = ('version', 'preset', 'colorMode', *COLOR_FIELDS, *FLOAT_FIELDS)

PRESETS = {
    'anime-silk': {
        'version': VERSION,
        'preset': 'anime-silk',
        'colorMode': 'source',
        'rootColor': '#1b1d2e',
        'baseColor': '#32354e',
        'tipColor': '#4a5074',
        'tipStart': 0.68,
        'strandDetail': 0.68,
        'specularStrength': 0.62,
        'specularWidth': 0.30,
        'rimStrength': 0.36,
        'occlusion': 0.62,
        'transmission': 0.16,
    },
    'anime-silk-lite': {
        'version': VERSION,
        'preset': 'anime-silk-lite',
        'colorMode': 'source',
        'rootColor': '#1b1d2e',
        'baseColor': '#32354e',
        'tipColor': '#4a5074',
        'tipStart': 0.68,
        'strandDetail': 0.35,
        'specularStrength': 0.54,
        'specularWidth': 0.36,
        'rimStrength': 0.28,
        'occlusion': 0.45,
        'transmission': 0.0,
    },
    'anime-matte': {
        'version': VERSION,
        'preset': 'anime-matte',
        'colorMode': 'source',
        'rootColor': '#1e1f2d',
        'baseColor': '#36384d',
        'tipColor': '#4e526b',
        'tipStart': 0.72,
        'strandDetail': 0.55,
        'specularStrength': 0.28,
        'specularWidth': 0.48,
        'rimStrength': 0.22,
        'occlusion': 0.68,
        'transmission': 0.08,
    },
    'anime-gloss': {
        'version': VERSION,
        'preset': 'anime-gloss',
        'colorMode': 'source',
        'rootColor': '#1a1c2d',
        'baseColor': '#343854',
        'tipColor': '#586288',
        'tipStart': 0.64,
        'strandDetail': 0.72,
        'specularStrength': 0.80,
        'specularWidth': 0.22,
        'rimStrength': 0.44,
        'occlusion': 0.56,
        'transmission': 0.20,
    },
}


def _hex(value, field):
    if not isinstance(value, str):
        raise ValueError(f'hair_material.{field} must be a 6-digit hex color')
    text = value.strip()
    if not text.startswith('#'):
        text = '#' + text
    if not HEX_RE.fullmatch(text):
        raise ValueError(f'hair_material.{field} must be a 6-digit hex color: {value!r}')
    return text.lower()


def _unit(value, field):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0.0 <= float(value) <= 1.0:
        raise ValueError(f'hair_material.{field} must be a finite number in [0, 1]: {value!r}')
    return round(float(value), 4)


def resolve_hair_material(raw, *, dye=None, recolor=0):
    """Validate and expand a hair_material dict or preset name into a fully resolved versioned contract."""
    if raw is None:
        return None
    if isinstance(raw, str):
        raw = {'preset': raw}
    if not isinstance(raw, dict):
        raise ValueError('hair_material must be an object or preset name')
    unknown = sorted(set(raw) - set(ALL_FIELDS))
    if unknown:
        raise ValueError(f'Unknown hair_material field(s): {", ".join(unknown)}')
    if 'version' in raw:
        v = raw['version']
        if type(v) is not int or v != VERSION:
            raise ValueError(f'Unsupported hair_material.version: {v!r} (expected {VERSION})')
    preset = raw.get('preset', 'anime-silk')
    if not isinstance(preset, str) or preset not in PRESETS:
        raise ValueError(f'Unknown hair_material.preset: {preset!r} (choices: {", ".join(sorted(PRESETS))})')
    out = dict(PRESETS[preset])
    if 'colorMode' in raw:
        mode = raw['colorMode']
        if not isinstance(mode, str) or mode not in COLOR_MODES:
            raise ValueError(f'Invalid hair_material.colorMode: {mode!r} (choices: {", ".join(COLOR_MODES)})')
        out['colorMode'] = mode
    # Reject contradictory color requests explicitly so presets/dyes never silently fight each other.
    explicit_colors = [k for k in COLOR_FIELDS if k in raw and raw[k] != out[k]]
    if out['colorMode'] == 'source' and explicit_colors and 'colorMode' in raw:
        raise ValueError(
            f'Contradictory hair_material: colorMode="source" cannot override {", ".join(explicit_colors)}; '
            'set colorMode="gradient" or omit color overrides'
        )
    if out['colorMode'] == 'source' and recolor:
        raise ValueError('Contradictory hair_material: colorMode="source" conflicts with hair.recolor=1; use colorMode="dye"')
    for k in COLOR_FIELDS:
        if k in raw:
            out[k] = _hex(raw[k], k)
    if out['colorMode'] == 'dye' and dye is not None and 'baseColor' not in raw:
        out['baseColor'] = _hex(dye, 'baseColor')
    for k in FLOAT_FIELDS:
        if k in raw:
            out[k] = _unit(raw[k], k)
    out['version'] = VERSION
    out['preset'] = preset
    return out


def parse_material_override(field, text):
    """Parse a single CLI --set hair_material.<field>=<value> override cleanly."""
    if field not in ALL_FIELDS:
        raise ValueError(f'Unknown hair_material field: {field}')
    if field == 'version':
        val = int(text)
        if val != VERSION:
            raise ValueError(f'Unsupported hair_material.version: {val}')
        return val
    if field in ('preset', 'colorMode'):
        return text.strip().strip('"').strip("'")
    if field in COLOR_FIELDS:
        return _hex(text.strip().strip('"').strip("'"), field)
    return _unit(float(text), field)


def material_catalog():
    return {
        'version': VERSION,
        'presets': sorted(PRESETS),
        'defaults': PRESETS,
        'colorModes': list(COLOR_MODES),
        'floatRange': [0.0, 1.0],
        'floatFields': list(FLOAT_FIELDS),
        'colorFields': list(COLOR_FIELDS),
    }


def generate_strand_map(path=STRAND_MAP, size=512):
    """Create a deterministic, seamless linear RGBA hair-strand data texture.

    Channels (Linear / NoColorSpace):
      R: Multi-frequency micro-strand albedo/height variation (0..1)
      G: Analytical dH/dU horizontal micro-normal slope (0.5 = flat)
      B: Stepped per-fiber Kajiya-Kay tangent shift / ID (0.5 = neutral)
      A: Micro-groove ambient occlusion between individual hairs (0..1)
    """
    rng = np.random.default_rng(20261229)
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float64)
    v = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float64)
    uu, vv = np.meshgrid(u, v)

    # Organic gentle wave along V (strictly periodic in [0, 1) so mipmap tiling is seamless!)
    wave = 0.008 * np.sin(2.0 * np.pi * vv) + 0.004 * np.cos(4.0 * np.pi * vv + 1.1)
    u_w = (uu + wave) % 1.0

    # Multi-frequency periodic fiber harmonics along U with analytical derivative dH/dU
    # Capped at <=53 cycles on 512px (>=9.6 px/cycle) so bilinear filtering stays 100% moire-free at grazing angles.
    height = np.zeros_like(u_w)
    dh_du = np.zeros_like(u_w)
    freqs = (8, 15, 24, 37, 53)
    amps = (0.24, 0.26, 0.22, 0.16, 0.12)
    for freq, amp in zip(freqs, amps):
        ph = rng.uniform(0.0, 2.0 * np.pi)
        v_mod = 1.0 + 0.12 * np.sin(2.0 * np.pi * (vv * rng.integers(1, 3) + rng.uniform()))
        arg = 2.0 * np.pi * freq * u_w + ph
        height += amp * v_mod * np.cos(arg)
        dh_du += -amp * v_mod * (2.0 * np.pi * freq) * np.sin(arg)

    # Normalize height to [0, 1] and slope to [0, 1] centered at 0.5
    h_norm = (height - height.min()) / max(1e-9, height.max() - height.min())
    slope_scale = np.percentile(np.abs(dh_du), 98.5)
    g_norm = np.clip(0.5 + 0.46 * (dh_du / max(1e-9, slope_scale)), 0.0, 1.0)

    # Stepped per-fiber tangent shift (B channel): 32 silk sub-strands across card width,
    # with smooth 40% transitions so hardware mipmaps stay completely shimmer-free!
    n_fibers = 32
    fiber_vals = rng.uniform(-1.0, 1.0, size=n_fibers)
    idx_f = u_w * n_fibers
    i0 = np.floor(idx_f).astype(int) % n_fibers
    i1 = (i0 + 1) % n_fibers
    frac = idx_f - np.floor(idx_f)
    blend = np.clip((frac - 0.60) / 0.40, 0.0, 1.0)
    blend = blend * blend * (3.0 - 2.0 * blend)
    shift = fiber_vals[i0] * (1.0 - blend) + fiber_vals[i1] * blend
    shift *= 0.88 + 0.12 * np.cos(2.0 * np.pi * vv + fiber_vals[i0] * 3.1)
    b_norm = np.clip(0.5 + 0.46 * shift, 0.0, 1.0)

    # Micro-groove AO (A channel): deeper crevices between sub-strands, brighter crowns
    groove = np.clip(0.42 + 0.58 * (h_norm ** 0.85), 0.0, 1.0)

    rgba = np.stack([h_norm, g_norm, b_norm, groove], axis=-1)
    img = Image.fromarray(np.round(rgba * 255.0).astype(np.uint8), mode='RGBA')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format='PNG', optimize=True)
    return path


def ensure_strand_map(path=STRAND_MAP):
    path = Path(path)
    if not path.is_file():
        generate_strand_map(path)
    return path
