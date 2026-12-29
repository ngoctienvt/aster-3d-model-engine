"""High-craft procedural 2D anime texture atlas painter (color, emit, orm, normal) for Aster Atelier creatures.

Generates a 4x4 tiled atlas (1024x1024 for regular foes, 2048x2048 for bosses) with crisp
Genshin/Wuthering-Waves-style hand-painted anime detail:
  - Gothic cathedral lacework, pointed arches, and embroidered brocade hems
  - Layered anime fur brushstrokes and frost-gradient ice blades
  - Beveled basalt armor panel seams, rivets, and glowing lavender energy fissures
  - Polished mirror-ice diagonal crystal reflections and rune inlays
  - Ornate antique cathedral bronze filigree with metallic ORM channel
"""
from __future__ import annotations
import numpy as np
from scipy.ndimage import gaussian_filter

# Tile IDs (0..15) in the 4x4 UV atlas
TILES = {
    'fur_dark':        0,
    'fur_chest':       1,
    'basalt_plate':    2,
    'basalt_trim':     3,
    'cloth_robe':      4,
    'cloth_stole':     5,
    'cloth_dark':      6,
    'ice_crystal':     7,
    'ice_mane':        8,
    'ice_mantle':      9,
    'ice_mirror':     10,
    'bronze_ornate':  11,
    'stone_visage':   12,
    'glow_crystal':   13,
    'glow_seam':      14,
    'leather_dark':   15,
}


def _hex(h: str) -> np.ndarray:
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def _fbm(u: np.ndarray, v: np.ndarray, freq_u: float = 6.0, freq_v: float = 6.0, seed: int = 0) -> np.ndarray:
    """Deterministic smooth multi-octave tileable procedural noise in [0, 1]."""
    out = np.zeros_like(u, dtype=np.float32)
    amp = 0.55
    for k in range(4):
        fu = freq_u * (2 ** k)
        fv = freq_v * (2 ** k)
        p1 = 1.7 * k + 0.9 * seed
        p2 = 2.3 * k + 1.4 * seed
        wave = (
            np.sin(2.0 * np.pi * (u * fu + 0.35 * np.sin(2.0 * np.pi * v * fv + p1)) + p2)
            * np.cos(2.0 * np.pi * (v * fv - 0.25 * np.cos(2.0 * np.pi * u * fu + p2)) + p1)
        )
        out += amp * (0.5 + 0.5 * wave)
        amp *= 0.48
    return np.clip(out / 1.05, 0.0, 1.0)


def _gothic_arch(u: np.ndarray, v: np.ndarray, repeat_u: float = 4.0, y0: float = 0.12, y1: float = 0.78) -> np.ndarray:
    """Crisp pointed Gothic lancet arch line mask in [0, 1]."""
    lu = (u * repeat_u) % 1.0
    x = np.abs(lu - 0.5) * 2.0  # 0 at center, 1 at pillar edge
    # Pointed arch curve: y = y1 - (y1 - y0_arch) * x^1.55
    arch_y = y1 - (y1 - (y0 + 0.22)) * (x ** 1.45)
    arch_line = np.exp(-((v - arch_y) / 0.022) ** 2) * (v >= y0)
    pillar = np.exp(-((1.0 - x) / 0.06) ** 2) * (v >= y0) * (v <= arch_y + 0.02)
    base_line = np.exp(-((v - y0) / 0.018) ** 2)
    inner_arch_y = (y1 - 0.11) - ((y1 - 0.11) - (y0 + 0.16)) * (np.clip(x / 0.78, 0.0, 1.0) ** 1.45)
    inner_line = np.exp(-((v - inner_arch_y) / 0.015) ** 2) * (x < 0.78) * (v >= y0 + 0.04)
    return np.clip(np.maximum.reduce([arch_line, pillar * 0.9, base_line * 0.8, inner_line * 0.75]), 0.0, 1.0)


def _paint_tile(tid: int, n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Paint one (n, n) tile returning (color[0..1], emit[0..1], orm[0..1], height[0..1])."""
    lin = np.linspace(0.0, 1.0, n, dtype=np.float32)
    U, V = np.meshgrid(lin, lin[::-1])  # the picture's top row is v = 1 (see map_tile_uv)
    col = np.zeros((n, n, 3), dtype=np.float32)
    emit = np.zeros((n, n, 3), dtype=np.float32)
    orm = np.zeros((n, n, 3), dtype=np.float32)
    orm[..., 0] = 1.0   # AO
    orm[..., 1] = 0.82  # Roughness
    orm[..., 2] = 0.0   # Metallic
    h = np.full((n, n), 0.5, dtype=np.float32)

    c_dark = _hex('23252e')
    c_mid  = _hex('3d414d')
    c_hi   = _hex('6b7080')
    c_pale = _hex('929ab1')
    c_ice_s = _hex('a9b6c6')
    c_ice_m = _hex('d4dfec')
    c_ice_l = _hex('eef4fa')
    c_ice_w = _hex('fafdff')
    c_lav  = _hex('c9a8ff')
    c_lavw = _hex('f2e2ff')
    c_brz0 = _hex('5b492c')
    c_brz1 = _hex('9a8255')
    c_brz2 = _hex('cbb37e')

    # u runs from a plate's rim (0) to its ridge (1), or once round a body; v from its foot or root (0) to its top or tip (1)
    V3 = V[..., None]

    def lay(under: np.ndarray, over: np.ndarray, k: np.ndarray) -> np.ndarray:
        return under + (over - under) * np.clip(k, 0.0, 1.0)[..., None]

    def edge_at(x: np.ndarray, at: float, soft: float = 0.012) -> np.ndarray:
        return np.clip((x - at) / soft, 0.0, 1.0)

    if tid == TILES['fur_dark']:
        # Two flat tones with long brushed clumps
        n1, n2 = _fbm(U, V, 4.0, 2.6, seed=1), _fbm(U, V, 7.0, 3.6, seed=5)
        col = lay(np.broadcast_to(_hex('3f4351'), col.shape), _hex('484d5d'), edge_at(n1, 0.52, 0.10))
        col = lay(col, _hex('545a6c'), 0.6 * edge_at(n2 * n1, 0.36, 0.04))
        col = lay(col, _hex('373b48'), 0.55 * edge_at(1.0 - n1, 0.64, 0.08))
        orm[..., 1] = 0.86
        h = 0.45 + 0.2 * n2

    elif tid == TILES['fur_chest']:
        # Dark clumps, lit towards the tip
        n1 = _fbm(U, V, 5.0, 1.4, seed=9)
        col = lay(np.broadcast_to(_hex('3a3e4b'), col.shape), _hex('4c5162'), edge_at(V + 0.35 * n1, 0.5, 0.05))
        col = lay(col, _hex('666c82'), edge_at(V + 0.3 * n1, 0.98, 0.05))
        orm[..., 1] = 0.84
        h = 0.48 + 0.2 * n1

    elif tid == TILES['basalt_plate'] or tid == TILES['basalt_trim']:
        # Chiselled stone: a lit rim, one dark line inside it, and broad flat planes of colour
        light = tid == TILES['basalt_trim']
        n1 = _fbm(U, V, 1.6, 2.2, seed=2 + 3 * light)
        lo, mid_c, hi, rim_c = (_hex(c) for c in (('565b69', '6a7080', '818898', 'a9b1c2') if light else ('474b58', '585d6b', '6b7180', '969eb0')))
        col = lay(np.broadcast_to(mid_c, col.shape), hi, edge_at(V * 1.0 + n1 * 0.16, 0.74, 0.02))
        col = lay(col, lo, edge_at(1.0 - V + n1 * 0.16, 0.82, 0.02))
        col = lay(col, rim_c, (1.0 - edge_at(U, 0.2, 0.02)) * (0.55 + 0.45 * V))
        col = lay(col, _hex('33363f'), 0.85 * edge_at(U, 0.2, 0.01) * (1.0 - edge_at(U, 0.29, 0.02)))
        orm[..., 1] = 0.62
        orm[..., 2] = 0.12
        h = 0.5 + 0.2 * (1.0 - edge_at(U, 0.2, 0.05))

    elif tid == TILES['cloth_robe']:
        # Heavy cloth: painted folds that die out upwards, and a plain paler hem
        fold = np.cos(2.0 * np.pi * U * 4.0 + 2.2 * np.sin(V * 2.6)) * (0.75 + 0.25 * np.cos(2.0 * np.pi * U * 2.0 + 1.0))
        n1 = _fbm(U, V, 3.0, 1.2, seed=4)
        col = lay(np.broadcast_to(_hex('41454f'), col.shape), _hex('4a4f5d'), edge_at(fold * (1.1 - 0.5 * V) + n1 * 0.4, 0.62, 0.10))
        col = lay(col, _hex('383c47'), 0.8 * edge_at(-fold * (1.05 - 0.6 * V), 0.5, 0.10))
        col = lay(col, _hex('747b8d'), (1.0 - edge_at(V, 0.045, 0.006)))
        col = lay(col, _hex('2c2f38'), 0.8 * edge_at(V, 0.045, 0.004) * (1.0 - edge_at(V, 0.06, 0.006)))
        orm[..., 1] = 0.88
        h = 0.5 + 0.12 * fold

    elif tid == TILES['cloth_stole']:
        # A pale stole: gilded border, light running down to its point
        edge = np.minimum(U, 1.0 - U)
        col = lay(np.broadcast_to(_hex('cfd6e2'), col.shape), _hex('e9edf4'), edge_at(V, 0.45, 0.4))
        glow = np.exp(-((np.abs(U - 0.5) - 0.16 - 0.10 * np.sin(V * 26.0)) / 0.028) ** 2) * (1.0 - edge_at(V, 0.34, 0.1)) * edge_at(V, 0.06, 0.05)
        col = lay(col, _hex('b48cf5'), glow)
        emit = _hex('7a48d8') * (0.45 * glow[..., None])
        col = lay(col, c_brz1, 1.0 - edge_at(np.minimum(edge, V * 0.5), 0.10, 0.02))
        orm[..., 1] = 0.75
        h = 0.5 + 0.2 * (1.0 - edge_at(edge, 0.10, 0.02))

    elif tid == TILES['cloth_dark']:
        # A ribbon or under-sleeve, with sung lines glowing near its end
        edge = np.minimum(U, 1.0 - U)
        fold = np.cos(2.0 * np.pi * U * 3.0 + 2.0 * V)
        col = lay(np.broadcast_to(_hex('3b3f4b'), col.shape), _hex('4b5060'), edge_at(fold, 0.2, 0.2))
        rune = sum(np.exp(-((U - 0.5 - (i - 1) * 0.13 - 0.22 * np.sin(V * 11.0 + i * 0.5)) / 0.016) ** 2) for i in range(3))
        rune = np.clip(rune, 0.0, 1.0) * edge_at(V, 0.10, 0.06) * (1.0 - edge_at(V, 0.42, 0.12)) * edge_at(edge, 0.12, 0.03)
        col = lay(col, _hex('a97cf0'), rune)
        emit = _hex('7a48d8') * (0.6 * rune[..., None])
        col = lay(col, _hex('6d7486'), 1.0 - edge_at(edge, 0.06, 0.012))
        orm[..., 1] = 0.88
        h = 0.5 + 0.1 * fold

    elif tid == TILES['ice_crystal']:
        # Cut ice: pale planes with a cool foot and a white rim
        plane = np.where(((U * 1.7 + V * 2.3) % 1.0) > 0.5, 1.0, 0.0)
        col = lay(np.broadcast_to(_hex('b9cbdd'), col.shape), _hex('dbe6f1'), 0.45 + 0.55 * V)
        col = lay(col, _hex('c5d5e5'), 0.55 * plane)
        col = lay(col, c_ice_w, 1.0 - edge_at(U, 0.14, 0.03))
        col = lay(col, _hex('9db4cc'), 0.6 * edge_at(U, 0.14, 0.01) * (1.0 - edge_at(U, 0.2, 0.02)))
        orm[..., 1] = 0.36
        h = 0.5 + 0.12 * plane

    elif tid == TILES['ice_mane']:
        # Frosted fur: blue-grey at the root, white at the tip, a few drawn strands
        n1 = _fbm(U, V, 5.0, 1.0, seed=6)
        col = lay(np.broadcast_to(_hex('8fa3bd'), col.shape), _hex('bccbdc'), edge_at(V + 0.16 * n1, 0.24, 0.06))
        col = lay(col, _hex('dfe8f1'), edge_at(V + 0.22 * n1, 0.52, 0.06))
        col = lay(col, c_ice_w, edge_at(V + 0.2 * n1, 0.86, 0.06))
        orm[..., 1] = 0.5
        h = 0.45 + 0.2 * n1

    elif tid == TILES['ice_mantle']:
        # Ivory cloth with engraved cathedral tracery and a bordered hem
        x = np.abs(((U * 6.0) % 1.0) - 0.5) * 2.0
        lancet = np.exp(-((V - (0.80 - 0.46 * x ** 1.7)) / 0.016) ** 2) + np.exp(-((V - (0.62 - 0.42 * np.clip(x / 0.74, 0, 1) ** 1.7)) / 0.013) ** 2) * (x < 0.74)
        web = np.exp(-((V - (0.36 + 0.44 * x ** 1.5)) / 0.014) ** 2)
        lines = np.clip(np.maximum(lancet, web), 0.0, 1.0) * edge_at(V, 0.14, 0.01) * (1.0 - edge_at(V, 0.84, 0.01))
        n1 = _fbm(U, V, 4.0, 1.4, seed=11)
        col = lay(np.broadcast_to(_hex('ccd4e1'), col.shape), _hex('e6ebf3'), edge_at(V * 0.6 + n1 * 0.5, 0.42, 0.08))
        col = lay(col, _hex('7f8ca6'), lines)
        col = lay(col, _hex('f3f6fa'), 1.0 - edge_at(V, 0.085, 0.01))
        col = lay(col, _hex('8f9bb0'), edge_at(V, 0.085, 0.006) * (1.0 - edge_at(V, 0.105, 0.008)))
        orm[..., 1] = 0.7
        h = 0.5 - 0.15 * lines

    elif tid == TILES['ice_mirror']:
        # Polished ice: broad slanted reflections over cool blue
        s1 = U * 0.62 + V * 0.5
        col = lay(np.broadcast_to(_hex('a9c1da'), col.shape), _hex('c9dbeb'), edge_at(V, 0.3, 0.5))
        for at, wide in ((0.30, 0.05), (0.52, 0.13), (0.70, 0.03), (0.86, 0.06)):
            col = lay(col, c_ice_w, 0.85 * edge_at(s1, at, 0.01) * (1.0 - edge_at(s1, at + wide, 0.01)))
        orm[..., 1] = 0.2
        h = np.full_like(U, 0.5)

    elif tid == TILES['bronze_ornate']:
        # Old bronze: flat warm tones, a bright rim, dull at its foot
        n1 = _fbm(U, V, 2.0, 2.0, seed=8)
        col = lay(np.broadcast_to(_hex('7d6844'), col.shape), _hex('9c8358'), edge_at(U + 0.05 * n1, 0.16, 0.05))
        col = lay(col, _hex('c3aa77'), edge_at(U + 0.05 * n1, 0.52, 0.03) * (1.0 - edge_at(U + 0.05 * n1, 0.80, 0.03)))
        col = lay(col, _hex('5a4a30'), 0.7 * (1.0 - edge_at(V, 0.07, 0.03)))
        orm[..., 1] = 0.36
        orm[..., 2] = 0.7
        h = 0.5 + 0.1 * n1

    elif tid == TILES['stone_visage']:
        n1 = _fbm(U, V, 2.0, 2.0, seed=12)
        col = lay(np.broadcast_to(_hex('3c404c'), col.shape), _hex('484d5b'), edge_at(n1 * 0.12 + U * 0.8, 0.45, 0.05))
        col = lay(col, _hex('5a6070'), edge_at(n1 * 0.12 + U * 0.8, 0.78, 0.03))
        orm[..., 1] = 0.72
        h = 0.5 + 0.08 * n1

    elif tid == TILES['glow_crystal'] or tid == TILES['glow_seam']:
        # Lavender light: it must stay violet once lit, so its paint is deep and its own light modest
        seam = tid == TILES['glow_seam']
        plane = np.where(((U * 2.0 + V * 1.5) % 1.0) > 0.5, 1.0, 0.0) * (not seam)
        col = lay(np.broadcast_to(_hex('8f5be8'), col.shape), _hex('b48cf5'), 0.75 * plane + 0.25 * V)
        emit = lay(np.broadcast_to(_hex('7a3fe0'), col.shape), _hex('a874ff'), 0.6 * plane) * (0.62 if seam else 0.5)
        orm[..., 1] = 0.3
        h = 0.5 + 0.1 * plane

    else:  # leather_dark
        n1 = _fbm(U, V, 3.0, 3.0, seed=13)
        col = lay(np.broadcast_to(_hex('24262e'), col.shape), _hex('30333d'), edge_at(n1, 0.5, 0.06))
        orm[..., 1] = 0.82
        h = 0.5 + 0.08 * n1

    return np.clip(col, 0.0, 1.0), np.clip(emit, 0.0, 1.0), np.clip(orm, 0.0, 1.0), h


def _height_to_normal(height_map: np.ndarray, strength: float = 2.2) -> np.ndarray:
    """Convert scalar heightfield (H, W) into tangent-space RGB normal map uint8."""
    sm = gaussian_filter(height_map, sigma=0.8)
    gy, gx = np.gradient(sm)
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(nx)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv) * 0.5 + 0.5, (ny * inv) * 0.5 + 0.5, (nz * inv) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def build_anime_atlas(tex_size: int = 1024) -> list[tuple[str, np.ndarray]]:
    """Build 4x4 tiled (color, emit, orm, normal) RGB uint8 textures at `tex_size x tex_size`."""
    tile_px = tex_size // 4
    color = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    emit = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    orm = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    height = np.zeros((tex_size, tex_size), dtype=np.float32)

    for tid in range(16):
        row, col_idx = divmod(tid, 4)
        y0, y1 = row * tile_px, (row + 1) * tile_px
        x0, x1 = col_idx * tile_px, (col_idx + 1) * tile_px
        tc, te, to, th = _paint_tile(tid, tile_px)
        color[y0:y1, x0:x1] = tc
        emit[y0:y1, x0:x1] = te
        orm[y0:y1, x0:x1] = to
        height[y0:y1, x0:x1] = th

    return [
        ('color',  np.clip(color * 255.0, 0, 255).astype(np.uint8)),
        ('emit',   np.clip(emit * 255.0, 0, 255).astype(np.uint8)),
        ('orm',    np.clip(orm * 255.0, 0, 255).astype(np.uint8)),
        ('normal', _height_to_normal(height, strength=2.4)),
    ]


def map_tile_uv(local_uv: np.ndarray, tile_id: int, pad: float = 0.015) -> np.ndarray:
    """Remap local [0, 1]^2 UVs into cell `tile_id` (0..15) of the 4x4 atlas with safe bleed margin."""
    row, col_idx = divmod(int(tile_id), 4)
    u = np.clip(local_uv[..., 0], 0.0, 1.0)
    v = np.clip(local_uv[..., 1], 0.0, 1.0)
    # glTF UV origin: (0,0) = top-left of PNG image
    atlas_u = (col_idx + pad + (1.0 - 2.0 * pad) * u) / 4.0
    atlas_v = (row + pad + (1.0 - 2.0 * pad) * (1.0 - v)) / 4.0
    return np.stack([atlas_u, atlas_v], axis=-1)
