"""Small relief that lives only in pictures: weave, quilting, rivets, grooves.

Every function gets a picture-sized grid over one patch: s and t are centimetres along its width and length, wide and long its full size.
It returns height in centimetres, a colour factor and roughness. Repeats fit a whole number of times, so closed rings have no seam.
"""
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


def cloth(s, t, wide, long, seed, density):
    """Quilted lining: diamond stitching with a fine twill between the seams."""
    a, b = fitted(wide, 5.2), fitted(long, 5.2)
    x, y = a * s / wide, b * t / long
    seam = np.minimum(np.abs((x + y + .5) % 1 - .5), np.abs((x - y + .5) % 1 - .5))
    pillow = 1 - np.exp(-(seam / .10)**2)
    twill = np.sin(TAU * (fitted(wide, .42) * s / wide + fitted(long, .42) * t / long))
    return .085 * pillow + .006 * twill * pillow, .80 + .20 * pillow, np.full(s.shape, .92)


def steel(s, t, wide, long, seed, density):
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


def gold(s, t, wide, long, seed, density):
    """Polished trim. Any relief on cords this thin turns into blots under the toon shader's two light steps."""
    return np.zeros(s.shape), np.ones(s.shape), np.full(s.shape, .34)


KINDS = {'cloth': cloth, 'steel': steel, 'gold': gold}
