"""Numbers an agent can read instead of looking at pictures.

python props/check.py chest                      light mesh against its detailed source
python props/check.py chest --sheet front.png …  light mesh against reference views
Reference files are named front/side/back/top, subject on a transparent or flat background.
"""
import json
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = 768
# Right and up axes of each orthographic view. Z up, front looks along +Y.
VIEWS = {'front': ((0, 1), (2, 1)), 'side': ((1, 1), (2, 1)), 'back': ((0, -1), (2, 1)), 'top': ((0, 1), (1, 1))}


def mask(points, faces, view, box):
    (a, sa), (b, sb) = VIEWS[view]
    flat = np.stack([points[:, a] * sa, points[:, b] * sb], 1)
    low, scale = box
    q = (flat - low) * scale + 8
    q[:, 1] = SIZE - q[:, 1]
    img = Image.new('1', (SIZE, SIZE))
    draw = ImageDraw.Draw(img)
    for tri in q[faces]:
        draw.polygon([tuple(p) for p in tri], fill=1)
    return np.asarray(img)


def frame(points, view):
    (a, sa), (b, sb) = VIEWS[view]
    flat = np.stack([points[:, a] * sa, points[:, b] * sb], 1)
    low = flat.min(0)
    return low, (SIZE - 16) / (flat.max(0) - low).max()


def reference(file):
    """Cut the subject out and fit it to the same frame as the model."""
    im = Image.open(file).convert('RGBA')
    px = np.asarray(im).astype(int)
    solid = px[..., 3] > 127
    if solid.all():
        solid = np.abs(px[..., :3] - px[0, 0, :3]).sum(-1) > 36
    y, x = np.where(solid)
    if not len(x):
        raise SystemExit(f'No subject found in {file}')
    crop = Image.fromarray(solid[y.min():y.max() + 1, x.min():x.max() + 1])
    k = (SIZE - 16) / max(crop.size)
    crop = crop.resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))))
    out = Image.new('1', (SIZE, SIZE))
    out.paste(crop, (8, SIZE - 8 - crop.height))
    return np.asarray(out)


def overlap(a, b):
    return round(100 * float((a & b).sum() / (a | b).sum()), 2)


def mesh_health(points, faces):
    p = points[faces]
    area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
    return {'zero_area': int((area < 1e-10).sum())}, area


def uv_health(uv, area, texture):
    """Overlap counts pixel centres strictly inside more than one triangle."""
    n = 1024
    grid = np.zeros((n, n), np.uint8)
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    cross = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    for tri, twice in zip(uv * n, cross * n * n):
        if abs(twice) < 1e-6:
            continue
        lo = np.floor(tri.min(0)).astype(int).clip(0, n - 1)
        hi = np.ceil(tri.max(0)).astype(int).clip(1, n)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        hit = np.ones(x.shape, bool)
        for a, b in zip(tri, np.roll(tri, -1, 0)):
            hit &= ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / twice > 1e-5
        grid[lo[1]:hi[1], lo[0]:hi[0]] += hit
    area_uv = area[:len(uv)]
    good = area_uv > 1e-7
    density = np.sqrt(np.abs(cross[good]) / 2 / area_uv[good]) * texture / 100
    return {'uv_used_pct': round(50 * float(np.abs(cross).sum()), 1), 'uv_overlap_px': int((grid > 1).sum()),
            'px_per_cm': [round(float(v), 1) for v in np.percentile(density, [5, 50, 95])]}


def main(name, sheet):
    folder = Path(os.environ.get('PROP_OUT', HERE / 'out')) / name
    game, source = np.load(folder / 'game.npz'), np.load(folder / 'source.npz')
    info = json.loads((folder / 'report.json').read_text())
    p, f = game['points'], game['faces']
    result = {'name': name, 'triangles': len(f), 'outline_pct': {}}
    files = {Path(s).stem.lower(): s for s in sheet}
    for view in (files or VIEWS):
        if view not in VIEWS:
            raise SystemExit('Name reference files front, side, back or top')
        if files:
            result['outline_pct'][view] = overlap(mask(p, f, view, frame(p, view)), reference(files[view]))
        else:
            box = frame(source['points'], view)
            result['outline_pct'][view] = overlap(mask(p, f, view, box),
                                                  mask(source['points'], source['faces'], view, box))
    health, area = mesh_health(p, f)
    result.update(health)
    result['open_edges'] = info['open_edges']      # before hidden faces are removed
    result.update(uv_health(np.load(folder / 'uv.npy'), area, info['texture']))
    size = p.max(0) - p.min(0)
    result['size_cm'] = [round(float(v) * 100, 1) for v in size]
    limit = 90 if files else 97
    result['issues'] = [v for v, n in result['outline_pct'].items() if n < limit]
    result['issues'] += [k for k in ('open_edges', 'zero_area', 'uv_overlap_px') if result[k]]
    if 'footprint' in info:
        fx, fy = info['footprint']
        span = info.get('tile_span', 1.5)
        eave = info.get('max_eave_overhang', 0.375)
        max_x, max_y = fx * span + 2.0 * eave + 0.05, fy * span + 2.0 * eave + 0.05
        min_z = info.get('min_z', 0.0)
        result['footprint_cells'] = [fx, fy]
        result['grounded_ok'] = abs(min_z) <= 0.03
        result['footprint_ok'] = bool(size[0] <= max_x and size[1] <= max_y)
        if not result['grounded_ok']:
            result['issues'].append('not_grounded')
        if not result['footprint_ok']:
            result['issues'].append('footprint_overhang')
    (folder / 'check.json').write_text(json.dumps(result, indent=1))
    print('CHECK', json.dumps(result))
    return bool(result['issues'])


if __name__ == '__main__':
    args = sys.argv[1:]
    refs = args[args.index('--sheet') + 1:] if '--sheet' in args else []
    sys.exit(main(args[0], refs))
