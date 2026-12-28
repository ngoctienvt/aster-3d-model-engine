"""Eye and eyelid pictures plus the curved patches that carry them."""
import numpy as np
from field import step


SLANT = .14


def outline(t):
    """Almond outline in a unit box, t in turns from the inner corner over the top. u: 0 inner, 1 outer."""
    a = t * 2 * np.pi
    u = -np.cos(a)
    up = np.sin(a)
    v = np.where(up > 0, np.abs(up)**.80 * (.80 + .20 * u), -(np.abs(up)**.9) * .78)
    return u * .97, v + SLANT * u


def patch(spec, grid, rings=6, spokes=28, lift=None):
    """Fan of rings snapped to the head. Returns vertices, triangles and unit-box uv."""
    global SLANT
    e = spec.EYE
    SLANT = e.get('slant', .14)                  # Higher outer corners read as a glare.
    out = np.array(e['out'], float)
    out /= np.linalg.norm(out)
    side = np.cross([0, 0, 1], out)
    side /= np.linalg.norm(side)
    side *= np.sign(side[0])
    top = np.cross(out, side)
    top *= np.sign(top[2])
    u, v = outline(np.arange(spokes) / spokes)
    uv = [np.zeros((1, 2))] + [np.stack([u, v], 1) * r / rings for r in range(1, rings + 1)]
    uv = np.concatenate(uv)
    p = np.array(e['centre']) + uv[:, :1] * side * e['wide'] + uv[:, 1:] * top * e['tall'] + out * .05
    for _ in range(40):
        p = p - out * grid.distance(p)[:, None] * .8
    n, _ = grid.normal(p, .012)
    p = p + n * (e['lift'] if lift is None else lift)
    f = [(0, 1 + (k + 1) % spokes, 1 + k) for k in range(spokes)]
    for r in range(rings - 1):
        a, b = 1 + r * spokes, 1 + (r + 1) * spokes
        for k in range(spokes):
            j = (k + 1) % spokes
            f += [(a + k, a + j, b + j), (a + k, b + j, b + k)]
    f = np.array(f)
    a, b, c = p[f[0]]
    if np.dot(np.cross(b - a, c - a), out) < 0:
        f = f[:, ::-1]
    return p, f, uv, n


def inside(u, v):
    """1 at the centre, 0 on the almond outline."""
    t = np.arctan2(v - SLANT * u, -u) / (2 * np.pi) % 1
    a, b = outline(t)
    return 1 - np.hypot(u, v) / np.maximum(np.hypot(a, b), 1e-3)


def picture(spec, size=512):
    """Left half: open eye. Right half: closed lid."""
    global SLANT
    SLANT = spec.EYE.get('slant', .14)
    s = 3
    y, x = np.mgrid[0:size * s, 0:size * s].astype(np.float32)
    u, v = (x + .5) / (size * s) * 2 - 1, 1 - (y + .5) / (size * s) * 2
    u, v = u * 1.04, v * 1.04
    k = spec.COLORS
    img = np.repeat(np.array([[k[spec.EYE.get('ball', 'tooth')]]]), size * s, 0).repeat(size * s, 1).astype(np.float32)

    def lay(colour, amount):
        nonlocal img
        img = img + (np.asarray(colour, np.float32) - img) * np.clip(amount, 0, 1)[..., None]
    q = .012
    iu, iv = u + .03, (v + .06) / 1.10
    r = np.hypot(iu, iv)
    rim, top, low = np.array(spec.EYE.get('iris', ((.55, .25, .10), (1., .80, .28), (.90, .43, .12))))
    lay(rim, step(0, .66 - r, q))
    shade = np.clip((iv + .55) / 1.1, 0, 1)[..., None]
    lay_c = top * (1 - shade) + low * shade
    img = img + (lay_c - img) * step(0, .59 - r, q)[..., None]
    lay((.13, .10, .20), step(0, .33 - np.hypot(iu / spec.EYE.get('pupil', .80), iv), q))
    lay(spec.EYE.get('glint', (1., .90, .55)), step(0, .15 - np.hypot(iu / 1.5, iv + .43), .03) * .75)
    lay((.60, .62, .78), step(.40, v - SLANT * u, .10) * .45)
    edge = inside(u, v)
    thick = .05 + (.16 + .07 * u) * step(.30, (v - SLANT * u) / np.maximum(np.hypot(u, v), .05), .50)
    lay(k['nose'], step(0, thick - edge, .02))
    lay((1, 1, 1), step(0, .165 - np.hypot(u + .24, v - .20), q))
    lay((1, 1, 1), step(0, .070 - np.hypot(u - .26, v + .27), q))
    lid_name = spec.EYE.get('lid', 'cream')
    lid = np.repeat(np.array([[k[lid_name] * .94]]), size * s, 0).repeat(size * s, 1).astype(np.float32)
    arc = v - (-.42 + .30 * u**2 + .12 * u)
    open_eye, img = img, lid
    lay(k[lid_name], step(0, -arc, q))
    lay(k['nose'], step(0, .085 - np.abs(arc), q))
    both = np.concatenate([open_eye, img], 1)
    both[:12 * s, :12 * s] = k.get('snout', k['nose'])         # Free corner: colour of the nose piece.
    return both.reshape(size, s, size * 2, s, 3).mean((1, 3))


def sample(img, uv, right):
    h, w = img.shape[:2]
    x = np.clip(((uv[:, 0] / 1.04 + 1) / 2 + right) * w / 2, 0, w - 1).astype(int)
    y = np.clip((1 - uv[:, 1] / 1.04) / 2 * h, 0, h - 1).astype(int)
    return img[y, x]
