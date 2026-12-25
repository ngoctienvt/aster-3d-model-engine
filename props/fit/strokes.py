"""Small sculpting marks that belong to one character. Outside its radius a mark changes nothing."""
import numpy as np

KINDS = ('raise', 'groove', 'crease', 'flatten')
SMALLEST = .012                                # The skin is sampled every 5 mm, finer marks would alias.


def validate(strokes):
    seen = set()
    for s in strokes:
        name = s.get('id')
        if not name or name in seen:
            raise ValueError(f'Every stroke needs its own id, got {name!r}')
        seen.add(name)
        if s.get('kind') not in KINDS:
            raise ValueError(f'Stroke {name}: kind must be one of {KINDS}')
        points = np.asarray(s.get('points'), float)
        if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
            raise ValueError(f'Stroke {name}: points must be a list of [x, y, z] in metres')
        if not SMALLEST <= s.get('radius', 0) <= .30:
            raise ValueError(f'Stroke {name}: radius must be between {SMALLEST} and 0.30 m')
        if s['kind'] == 'flatten':
            if np.linalg.norm(s.get('normal', (0, 0, 0))) < 1e-6:
                raise ValueError(f'Stroke {name}: flatten needs the outward normal of the plane')
        elif not 0 < s.get('depth', 0) <= s['radius'] * .6:
            raise ValueError(f'Stroke {name}: depth must be positive and at most 60% of the radius')
    return list(strokes)


def distance(P, points):
    """Distance from every point to a polyline."""
    c = np.asarray(points, float)
    best = np.linalg.norm(P - c[0], axis=1)
    for a, b in zip(c[:-1], c[1:]):
        d = b - a
        t = np.clip(((P - a) @ d) / max(d @ d, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * d, axis=1))
    return best


def apply(P, d, strokes):
    """Change the skin distance d at rest-space points P (already mirrored)."""
    out = d
    for s in strokes:
        c, r = np.asarray(s['points'], float), s['radius']
        near = np.flatnonzero(((P > c.min(0) - r) & (P < c.max(0) + r)).all(1))
        if not len(near):
            continue
        t = np.clip(1 - distance(P[near], c) / r, 0, 1)
        mask = t if s['kind'] == 'crease' else t * t * (3 - 2 * t)
        if s['kind'] == 'flatten':
            n = np.asarray(s['normal'], float)
            height = (P[near] - c.mean(0)) @ (n / np.linalg.norm(n))
            change = mask * np.maximum(height - out[near], 0)
        else:
            change = mask * s['depth'] * (-1 if s['kind'] == 'raise' else 1)
        out = out.copy()
        out[near] += change.astype(out.dtype)
    return out
