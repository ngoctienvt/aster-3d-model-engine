"""Small relief that lives only in pictures: weaves, stitches, quilting, rivets, grooves.

Which weave a cloth patch gets is written per piece in weaves.json; patches not named there stay smooth.
Cloth threads are shade only: as relief they turn into stripes along the shadow edge of the toon shader.

Every function gets a picture-sized grid over one patch: s and t are centimetres along its width and length, wide and long its full size.
It returns height in centimetres, a colour factor and roughness. Repeats fit a whole number of times, so closed rings have no seam.
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage

TAU = 2 * np.pi


def fitted(length, step):
    return max(1, round(length / step))


def noise(shape, blur, seed):
    """Soft random field of about -1..1 that closes on itself sideways."""
    raw = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), blur, mode=('nearest', 'wrap'))
    return raw / (3 * raw.std() + 1e-12)


def border(t, long):
    return np.minimum(t, long - t)


def threads(s, t, wide, long, step):
    return TAU * fitted(wide, step) * s / wide, TAU * fitted(long, step) * t / long


def plain(s, t, wide, long, seed, density, closed):
    """Smooth cloth. Used for petals, beads and every cloth patch nobody has chosen a weave for."""
    return np.zeros(s.shape), np.ones(s.shape), np.full(s.shape, .85)


def linen(s, t, wide, long, seed, density, closed):
    """Threads crossing over and under, with a few thicker ones."""
    x, y = threads(s, t, wide, long, .36)
    weave = np.sin(x) * np.sin(y)
    slub = noise(s.shape, (.06 * density, 1.2 * density), seed) + noise(s.shape, (1.2 * density, .06 * density), seed + 1)
    return np.zeros(s.shape), 1 + .035 * weave + .035 * slub, np.full(s.shape, .92)


def twill(s, t, wide, long, seed, density, closed):
    """Fine diagonal ribs."""
    x, y = threads(s, t, wide, long, .5)
    rib = np.sin(x + y)
    return np.zeros(s.shape), 1 + .06 * rib, np.full(s.shape, .85)


def silk(s, t, wide, long, seed, density, closed):
    """No relief, only faint long threads."""
    return np.zeros(s.shape), 1 + .03 * noise(s.shape, (1.6 * density, .05 * density), seed), np.full(s.shape, .45)


def damask(s, t, wide, long, seed, density, closed):
    """Woven four-petal flowers in staggered rows. They differ by shade only, as in real damask."""
    a, b = fitted(wide, 4.2), fitted(long, 4.2)
    x, y = a * s / wide, b * t / long
    x = (x + .5 * (np.floor(y) % 2)) % 1 - .5
    y = y % 1 - .5
    r, angle = np.hypot(x, y), np.arctan2(y, x)
    soft = 1.5 / (density * wide / a)            # One and a half pixels, so the drawn edge stays clean.

    def step(d):
        return np.clip(.5 - d / (2 * soft), 0, 1)

    petals = step(r - (.10 + .20 * np.abs(np.cos(2 * angle)))) * step(.055 - r)
    ring = step(np.abs(r - .40) - .012)
    return np.zeros(s.shape), .95 + .13 * petals + .08 * ring, .60 - .15 * petals


def knit(s, t, wide, long, seed, density, closed):
    """Columns of small V stitches."""
    n, m = fitted(wide, .8), fitted(long, .6)
    x, y = n * s / wide % 1 - .5, m * t / long
    loop = np.cos(TAU * (y + np.abs(x))) * np.cos(np.pi * x)
    return np.zeros(s.shape), .97 + .07 * loop, np.full(s.shape, .95)


def leather(s, t, wide, long, seed, density, closed):
    """Even hide with soft wear and a line of stitches beside open edges."""
    grain, wear = noise(s.shape, .07 * density, seed), noise(s.shape, 1.6 * density, seed + 1)
    edge = border(t, long) if closed else np.minimum(border(t, long), border(s, wide))
    along = np.where((border(t, long) <= edge + 1e-9), fitted(wide, .9) * s / wide, fitted(long, .9) * t / long)
    stitch = np.exp(-((edge - .62) / .07)**2) * (np.abs(along % 1 - .5) < .32) * (min(wide, long) > 2.5)
    return .0015 * grain - .010 * stitch, 1 + .035 * grain + .05 * wear + .30 * stitch, np.clip(.55 + .1 * grain, .3, .8)


def quilt(s, t, wide, long, seed, density, closed):
    """Diamond stitching, for linings under armour."""
    a, b = fitted(wide, 5.2), fitted(long, 5.2)
    x, y = a * s / wide, b * t / long
    seam = np.minimum(np.abs((x + y + .5) % 1 - .5), np.abs((x - y + .5) % 1 - .5))
    pillow = 1 - np.exp(-(seam / .10)**2)
    return .085 * pillow, .80 + .20 * pillow, np.full(s.shape, .92)


def steel(s, t, wide, long, seed, density, closed):
    """Riveted plate: a groove along the edge, a rivet row and a worn bright rim."""
    height = np.zeros(s.shape)                   # Hammer marks are left out: they break the sharp light edge of the toon shader into blots.
    fine = noise(s.shape, (.05 * density, .9 * density), seed + 1)
    edge = border(t, long)
    n = fitted(wide, 4.6)
    ds, dt = ((n * s / wide) % 1 - .5) * wide / n, edge - 1.45
    r = np.sqrt(ds**2 + dt**2) if long > 4.5 else np.full(s.shape, 9.)
    dome = np.sqrt(np.clip(1 - (r / .21)**2, 0, 1))
    ring = np.exp(-((r - .27) / .05)**2)
    rim = np.exp(-(edge / .30)**2)
    groove = np.exp(-((edge - .85) / .07)**2) if long > 4.5 else np.zeros(s.shape)
    height += .07 * dome - .015 * ring - .022 * groove    # Brush lines stay out of the relief: they tear the sharp light edge of the toon shader.
    return height, 1 + .22 * rim + .16 * dome - .22 * ring - .20 * groove + .045 * fine, np.clip(.40 + .10 * fine - .12 * rim, .2, .9)


def gold(s, t, wide, long, seed, density, closed):
    """Polished trim. Any relief on cords this thin turns into blots under the toon shader's two light steps."""
    return np.zeros(s.shape), np.ones(s.shape), np.full(s.shape, .34)


CLOTH = {'plain': plain, 'linen': linen, 'twill': twill, 'silk': silk, 'damask': damask, 'knit': knit, 'leather': leather, 'quilt': quilt}
KINDS = {'cloth': plain, 'steel': steel, 'gold': gold}


def chosen(name, count):
    """Weave of every cloth patch of a piece, in the order its generator makes them."""
    picks = json.loads(Path(__file__).with_name('weaves.json').read_text(encoding='utf8')).get(name, {})
    wrong = [f'{k}: {v}' for k, v in picks.items() if int(k) >= count or v not in CLOTH]
    if wrong:
        raise ValueError(f'weaves.json, {name}: {", ".join(wrong)}. It has {count} cloth patches; weaves are {", ".join(CLOTH)}')
    return [picks.get(str(k), 'plain') for k in range(count)]
