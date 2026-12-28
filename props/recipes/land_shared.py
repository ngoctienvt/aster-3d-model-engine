"""Shared helpers for the Thanh Moc region scenery recipes (trees, rocks, props, small animals)."""
import math
from pathlib import Path
from mathutils import Matrix, Vector

ART = Path(__file__).resolve().parents[2] / 'art' / 'ink' / 'library' / 'scenery'
QUADS = [(.01, .51, .49, .99), (.51, .51, .99, .99), (.01, .01, .49, .49), (.51, .01, .99, .49)]


def leaves(k, atlas, name, clouds, middle, flat=.0, curtain=False):
    """clouds: (center, radius, height_span, count, card_size, seed). flat=1 lays cards into pine-like pads."""
    k.begin('canopy', direct_tex=str(ART / f'{atlas}.png'), alpha=True, mat_name=name, cull=False)
    for (cx, cy, cz), rad, span, count, size, seed in clouds:
        for i in range(count):
            t = (i + .5) / count
            a = seed * .73 + i * 2.399963
            r = rad * (.15 + .85 * math.sqrt(t))
            w = size * (.86 + .28 * ((i * 7 + seed) % 5) / 4)
            z = cz + span * (.55 - .85 * t) + .15 * math.sin(seed + i * 1.9)
            pitch = math.radians((14 + 22 * t) * (1 - flat) + 5 * flat)
            roll = math.radians((-10 + 20 * ((i * 5 + seed) % 7) / 6) * (1 - .6 * flat))
            yaw = a + .45 * math.sin(seed + i)
            if curtain:
                pitch, yaw, roll = math.radians(82), a + math.pi / 2, 0
            k.leaf_card((cx + r * math.cos(a), cy + r * math.sin(a), z), w, w * (1.25 if curtain else .95),
                        QUADS[(i + seed) % 4], name, yaw=yaw, pitch=pitch, roll=roll,
                        arch=.10 if flat else .26, droop=.08 if flat else .2, normal_center=Vector(middle))


def trunk(k, points, radii, mat='ink_bark', flare=.24, segs=10):
    def flute(a, u):
        return 1 + flare * max(0, 1 - u * 3) ** 1.4 * math.sin(a * 5 + .4) + .06 * math.cos(a * 3 - u * 4.5)
    k.tube(points, radii, mat, segs_hi=28, segs_lo=segs, wobble=.022, flute=flute, subdiv_hi=3)


def roots(k, count, reach, radius, height, mat='ink_bark', seed=0):
    for i in range(count):
        a = 2 * math.pi * i / count + .35 * math.sin(seed + i * 2.1)
        far = reach * (.8 + .35 * ((i * 5 + seed) % 7) / 6)
        c, s = math.cos(a), math.sin(a)
        c2, s2 = math.cos(a + .25 * (-1) ** i), math.sin(a + .25 * (-1) ** i)
        k.tube([(c * reach * .2, s * reach * .2, height), (c * far * .55, s * far * .55, height * .42), (c2 * far, s2 * far, radius * .15)],
               [radius, radius * .72, radius * .24], mat, segs_hi=14, segs_lo=5, wobble=.02, subdiv_hi=2)


def boughs(k, specs, mat='ink_bark'):
    for points, radii in specs:
        k.tube(points, radii, mat, segs_hi=14, segs_lo=5, wobble=.014, subdiv_hi=2)


def turn_z(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, 'Z')


def tilt(x=0, y=0, z=0):
    return turn_z(z) @ Matrix.Rotation(math.radians(y), 4, 'Y') @ Matrix.Rotation(math.radians(x), 4, 'X')
