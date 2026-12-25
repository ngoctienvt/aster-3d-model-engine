"""Normal and roughness maps for creatures, computed straight from the smooth design instead of a second mesh."""
import numpy as np

# Roughness by colour name; anything not listed is fur. A character may override with its own ROUGH table.
ROUGH = {'nose': .32, 'snout': .38, 'mouth': .42, 'tongue': .30, 'tooth': .22, 'horn': .40, 'claw': .35, 'scale': .48}
FUR = .88
STRANDS = .20                                  # Tilt of fur strands; higher looks like wire.
WAVES, LENGTHS = 40, (.007, .022)              # Number of ripples summed up and their widths in metres.


def corner_tangents(v, n, f, uv):
    """Tangent and handedness at every triangle corner, averaged the way game engines do (MikkTSpace)."""
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    area = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    sign = np.where(area >= 0, 1., -1.)
    face = (e1 * b[:, 1:] - e2 * a[:, 1:]) * sign[:, None]
    P = v[f]
    out = np.empty((len(f), 3, 3))
    for k in range(3):
        m = n[f[:, k]]
        t = face - m * np.einsum('ij,ij->i', face, m)[:, None]
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-20
        x, y = P[:, (k + 1) % 3] - P[:, k], P[:, (k + 2) % 3] - P[:, k]
        c = np.einsum('ij,ij->i', x, y) / (np.linalg.norm(x, axis=1) * np.linalg.norm(y, axis=1) + 1e-20)
        out[:, k] = t * np.arccos(np.clip(c, -1, 1))[:, None]
    key = np.column_stack([f.ravel(), np.round(uv.reshape(-1, 2) * 65536).astype(np.int64), np.repeat(sign, 3).astype(np.int64)])
    _, same = np.unique(key, axis=0, return_inverse=True)
    same = same.reshape(-1)
    total = np.zeros((same.max() + 1, 3))
    np.add.at(total, same, out.reshape(-1, 3))
    total /= np.linalg.norm(total, axis=1, keepdims=True) + 1e-20
    return total[same].reshape(-1, 3, 3), sign


def roughness(spec, paint, P):
    """The character's own paint, run once more with roughness in place of colour, so both maps share every edge."""
    table, colours = {**ROUGH, **getattr(spec, 'ROUGH', {})}, spec.COLORS
    keep = dict(colours)
    try:
        colours.update({k: np.full(3, table.get(k, FUR), np.float32) for k in keep})
        return paint(P)[:, 0]
    finally:
        colours.update(keep)


def strands(P, n, flow, amount, seed=7):
    """Tilt normals sideways to the growth direction with a sum of ripples; no grid, no seams, no repeats."""
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(WAVES, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    k = 2 * np.pi / np.exp(rng.uniform(*np.log(LENGTHS), WAVES))
    phase = rng.uniform(0, 2 * np.pi, WAVES)
    flow = flow - n * np.einsum('ij,ij->i', flow, n)[:, None]
    flow = flow / (np.linalg.norm(flow, axis=1, keepdims=True) + 1e-9)
    side = np.cross(n, flow)
    tilt, weight = np.zeros(len(P)), np.zeros(len(P))
    for i in range(WAVES):                     # Ripples that run along the hair fade out, those across it stay.
        s = np.exp(-(flow @ d[i])**2 * 90)
        tilt += np.sin(P @ d[i] * k[i] + phase[i]) * s
        weight += s * s
    tilt *= amount / np.sqrt(np.maximum(weight, .25) * .5)
    out = n + side * (np.clip(tilt, -2.2, 2.2) * STRANDS)[:, None]
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def tangent_space(detail, smooth, tangent, sign):
    """Detailed normals as seen from the light mesh, packed 0..1 with green up."""
    b = np.cross(smooth, tangent) * sign[:, None]
    out = np.stack([np.einsum('ij,ij->i', detail, x) for x in (tangent, b, smooth)], 1)
    out[:, 2] = np.maximum(out[:, 2], .05)
    return out / np.linalg.norm(out, axis=1, keepdims=True) * .5 + .5
