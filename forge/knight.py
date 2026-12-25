"""Heavy knight, upper body: gorget, breast and back plate, waist lames, tassets, pauldrons, full arms."""
import numpy as np
from shape import vec, mix, smooth, surface, tube, sin, cos, pi, TAU, SIDES, exp, unit, grid
from anatomy import ARMS, LEGS
from armour import wrap
from jacket import fit
from plate import plate, OLD_GOLD
from rig import CORE, limb, NAMES

CLOTH, DEEP, HIDE = '9c2433', '3a1424', '6b3d25'


def both(a, b, share):
    """A stiff part carried by two bones at a fixed share."""
    def give(p):
        j, w = np.zeros((len(p), 4), np.uint8), np.zeros((len(p), 4), np.float32)
        j[:, 0], j[:, 1] = NAMES.index(a), NAMES.index(b)
        w[:, 0], w[:, 1] = 1 - share, share
        return j, w
    return give


def dome(s, center, radii, a, e):
    x, y, z = center
    return vec(s * (x + radii[0] * cos(e) * cos(a)), y + radii[1] * sin(e), z + radii[2] * cos(e) * sin(a))


def quilt(obj, p, bind, columns):
    u = np.linspace(0, 1, p.shape[1])[None]
    groove = abs(cos(u * pi * columns))
    surface(obj, p, mix(DEEP, CLOTH, np.broadcast_to(.25 + .75 * smooth(groove / .5), p.shape[:2])), bind, 'cloth', wrap=True)


def chest(obj):
    u, v = grid(96, 20)
    quilt(obj, fit((u - .5) * TAU, 92 + 51 * v, 1.1), CORE, 24)
    # Breast plate: globe shape over the ribs, a keel down the middle, cut away for the arms and the neck.
    u, v = grid(72, 48)
    k = 2 * u - 1
    half = 1.62 - .78 * smooth((v - .45) / .5)
    a = k * half
    low = 107. - 1. * (1 - abs(k)) ** 1.5
    high = 140.6 - 4.6 * (1 - smooth(abs(k) / .8))
    y = low + (high - low) * v
    globe = exp(-((y - 122.5) / 9.5) ** 2) * cos(np.clip(a, -1.5, 1.5)) ** 1.0
    p = fit(a, y, 2.1)
    p[..., 2] += 3.1 * globe + 2.1 * np.clip(1 - abs(a) / .62, 0, 1) * smooth((y - 101) / 14) * smooth((143 - y) / 12)
    p[..., 0] *= 1 + .05 * globe
    # Pressed flutes fan out from the emblem.
    for at in (.34, .62):
        ridge = np.clip(1 - abs(abs(k) - at) / .1, 0, 1) * smooth((v - .3) / .16) * smooth((.93 - v) / .16)
        p += unit(p * [1, 0, 1]) * (1.7 * ridge)[..., None]

    def axis(p):
        return p * [0, 1, 0]

    plate(obj, p, CORE, axis(p), .9, .4, 1.7, .4, step=1.2, trim=OLD_GOLD,
          creases=(.5, *(.5 + s * (at + side) / 2 for s in SIDES for at in (.34, .62) for side in (-.1, 0, .1))))
    top = p
    # A second plate over the belly, pointed upwards: it splits the front in two clear shapes.
    k = 2 * u - 1
    a = k * 1.5
    low, high = 106.4 - .8 * (1 - abs(k)), 112.2 + 7.6 * (1 - abs(k)) ** 1.3
    y = low + (high - low) * v
    p = fit(a, y, 3.)
    globe = exp(-((y - 122.5) / 9.5) ** 2) * cos(a)
    p[..., 2] += 3.1 * globe + 2.1 * np.clip(1 - abs(a) / .62, 0, 1) * smooth((y - 101) / 14)
    plate(obj, p, CORE, axis(p), .8, .35, 1.2, .3, creases=(.5,), rivets=5.2)
    # Back plate.
    k = 2 * u - 1
    a = pi + k * (1.56 - .7 * smooth((v - .45) / .5))
    y = 106.5 + (140.5 - 106.5) * v - 1.6 * (1 - abs(k)) * v
    p = fit(a, y, 2.)
    plate(obj, p, CORE, axis(p), .8, .35, 1.4, .3, creases=(.5,), rivets=6.)
    # Shoulder straps with a buckle.
    for s in SIDES:
        t = np.linspace(-1, 1, 25)[:, None]
        w = np.linspace(-1.5, 1.5, 5)[None]
        p = vec(s * (10.6 + w), 143.6 - 3.6 * t ** 2, 9.6 * t + .8)
        n = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
        surface(obj, p, HIDE, CORE, 'leather', norm=n * np.sign(n[12, 2, 1]))
    # Waist lames, each one under the one above.
    for i in range(3):
        u, v = grid(96, 12)
        a = (u - .5) * TAU
        y = 100.4 - 3.9 * i + 5.6 * v - 2.6 * cos(a) * (cos(a) > 0) * (1 - v)
        p = fit(a, np.maximum(y, 86), 2.0 + .75 * i + 1.3 * (1 - v))
        p[..., 1] = y
        plate(obj, p, CORE, axis(p), .65, .3, 1.0, .2, rivets=7.5, closed=True)
    # Belt.
    a = np.linspace(-pi, pi, 97)[None]
    p = fit(np.repeat(a, 6, 0), np.linspace(102.9, 106.9, 6)[:, None], 3.2)
    surface(obj, p, HIDE, CORE, 'leather', wrap=True)
    for line in (p[0], p[-1]):
        tube(obj, line, .32, HIDE, CORE, 'leather', 7, front=(0, 1, 0))
    # Tassets over the thighs and a short cloth between them.
    for s in SIDES:
        u, v = grid(40, 40)
        k = 2 * u - 1
        a = s * (.42 + k * (.95 - .22 * (1 - v)))
        low = 73.5 + 6.5 * abs(k) ** 1.6
        y = low + (92.5 - low) * v
        p = wrap(LEGS, s, a, y, 1.9 + 3.4 * (1 - v))
        plate(obj, p, both('Hips', 'Thigh' + ('L' if s == 1 else 'R'), .85), p * [0, 1, 0] + [s * 9.2, 0, 0],
              .8, .4, 1.5, .4, creases=(.5,), trim=OLD_GOLD)
    u, v = grid(24, 24)
    x = (2 * u - 1) * (6.4 + 1.8 * (1 - v))
    y = 66 + 27 * v + 5 * abs(2 * u - 1) * (1 - v)
    fold = cos((2 * u - 1) * 7) * (1 - v) * .8
    surface(obj, vec(x, y, 12.2 + fold - .06 * x * x + 1.2 * (1 - v)), mix(DEEP, CLOTH, .55 + .35 * fold / .8 + .2 * v), 'Hips', 'cloth')
    # Emblem: enamel lozenge in a heavy gold frame.
    z = top[26, 36]
    for r, d, c, m in ((3.5, 1.0, OLD_GOLD, 'gold'), (2.3, 1.9, CLOTH, 'crystal')):
        ring = np.linspace(0, TAU, 5)
        g = np.array([[(r * sin(t) * f, r * 1.35 * cos(t) * f, d + h) for t in ring] for f, h in ((1.15, -.9), (1, 0), (0, .35 * r))]) + z
        for i in range(2):
            for j in range(4):
                cell = g[i:i + 2, j:j + 2]
                n = unit(np.cross(cell[0, 1] - cell[0, 0], cell[1, 0] - cell[0, 0]))
                turn = n[2] < 0 and n @ (cell.mean((0, 1)) - z) < 0
                surface(obj, cell, c, CORE, m, norm=np.broadcast_to(n, cell.shape), flip=bool(turn))
    # Gorget: two collars.
    for i in range(2):
        u, v = grid(72, 14)
        a = (u - .5) * TAU
        front = (1 + cos(a)) / 2
        lo, hi = 140.3 + 3.2 * i - 3.2 * front * (1 - i), 145.2 + 3.8 * i - .8 * front
        y = lo + (hi - lo) * v
        r = [12.6 - 4.2 * v, 7.9 - .7 * smooth(v) + .9 * smooth((v - .7) / .3)][i]
        p = vec(r * sin(a), y, r * .93 * cos(a) + .4)
        plate(obj, p, [(141, 'Chest'), (149, 'Neck')] if i else 'Chest', axis(p), .65, .3, .95, .22, trim=OLD_GOLD if i else None, closed=True)


def arms(obj):
    for s in SIDES:
        side = 'L' if s == 1 else 'R'
        bind = limb(s)
        u, v = grid(48, 40)
        p = wrap(ARMS, s, (u - .5) * TAU, 86.5 + 50 * v, .7)
        quilt(obj, p, bind, 10)
        # Upper arm, forearm: closed tubes, seam towards the body.
        for lo, hi, a0, b0 in ((113.8, 124.5, 1.5, 1.7), (91.5, 106.6, 1.1, 2.1)):
            u, v = grid(56, 30)
            a = -s * pi / 2 + u * TAU
            y = lo + (hi - lo) * v
            p = wrap(ARMS, s, a, y, a0 + (b0 - a0) * v + .7 * smooth(abs(2 * v - 1) / .3 - 2.3))
            plate(obj, p, bind, p[..., :1, :] * 0 + p.mean(1, keepdims=True), .65, .3, 1., .25, creases=(.5,), rivets=5. if lo > 100 else 0, closed=True)
        # Cuff opens towards the hand.
        u, v = grid(56, 24)
        a = -s * pi / 2 + u * TAU
        y = 84.2 + 11 * v - 1.8 * cos(a - s * pi / 2) * (1 - v)
        p = wrap(ARMS, s, a, np.maximum(y, 85.), 1.9 + 2.1 * (1 - v) ** 1.6)
        p[..., 1] = y
        plate(obj, p, 'Wrist' + side, p.mean(1, keepdims=True), .75, .35, 1.3, .3, creases=(.5,), trim=OLD_GOLD, closed=True)
        # Elbow: cup with a fan on the outside.
        elbow = both('Elbow' + side, 'Arm' + side, .5)
        c = (22.3, 110.2, -1.6)
        u, v = grid(40, 30)
        p = dome(s, c, (6.3, 6.2, 6.6), -.7 + (2 * u - 1) * 1.65, -.85 + 1.7 * v)
        plate(obj, p, elbow, np.array([c[0] * s, *c[1:]]), .8, .35, 1.1, .3, creases=(.5,))
        # Round guard on the outside of the joint, with a keel.
        u, v = grid(32, 32)
        k, m = 2 * u - 1, 2 * v - 1
        y, z = 6.6 * m * np.sqrt(1 - k * k / 2), 6.6 * k * np.sqrt(1 - m * m / 2)
        rise = 2.6 * (1 - (y * y + z * z) / 44) + 1.1 * np.clip(1 - abs(k) / .5, 0, 1)
        p = vec(s * (c[0] + 5.4 + rise), c[1] + y, c[2] + z)
        plate(obj, p, elbow, np.array([c[0] * s, *c[1:]]), .7, .35, 1.1, .3, step=1.1, creases=(.5,), trim=OLD_GOLD)


def shoulders(obj):
    for s in SIDES:
        side = 'L' if s == 1 else 'R'
        # Lower lames first; each sits under the next one up and points down on the outside.
        for i in range(3):
            u, v = grid(56, 24)
            k = 2 * u - 1
            a = k * (1.95 - .12 * i)
            low = 119.2 + 4.3 * i + 2.6 * abs(k)
            y = low + 7.4 * v
            r = 8.1 + .85 * i + 1.5 * (1 - v)
            x = 18.9 - .45 * i - .9 * v
            p = vec(s * (x + r * cos(a)), y, r * 1.04 * sin(a))
            plate(obj, p, both('Clavicle' + side, 'Arm' + side, .85 - .12 * i), p * [0, 1, 0] + [s * 18., 0, 0], .75, .35, 1.1, .28,
                  creases=(.5,), rivets=6.)
        # Cap: a big dome with a keel, its rim gilded.
        cap = both('Clavicle' + side, 'Arm' + side, .5)
        c = (17.4, 134.4, 0)
        u, v = grid(72, 48)
        k = 2 * u - 1
        a = k * (2.05 - .35 * v)
        e = .06 - .26 * (1 - abs(k)) ** 1.4 + 1.3 * v
        ridge = np.clip(1 - abs(a) / .5, 0, 1)
        p = dome(s, c, (11.6, 10.6, 12.4), a, e)
        p += unit(p - np.array([c[0] * s, *c[1:]])) * (1.7 * ridge * cos(e))[..., None]
        plate(obj, p, cap, np.array([c[0] * s, *c[1:]]), 1., .45, 1.9, .42, creases=(.5,), trim=OLD_GOLD)
        # Guard standing up beside the neck.
        u, v = grid(40, 20)
        k = 2 * u - 1
        a = k * 1.25
        tall = 7.2 * (1 - .75 * abs(k) ** 2)
        x = 21.8 - 8.6 * cos(a) + 1.1 * v
        p = vec(s * x, 141.6 - 2.6 * abs(k) ** 2 + tall * v, 9.4 * sin(a))
        plate(obj, p, cap, p * [0, 1, 1] + [s * 60, 0, 0], .7, .35, 1.1, .25, trim=OLD_GOLD)


PARTS = {'knight-chest': chest, 'knight-arms': arms, 'knight-shoulders': shoulders}


if __name__ == '__main__':
    from pathlib import Path
    from glb import Part
    import occlusion
    out = Path(__file__).resolve().parents[1] / 'props/out/knight'
    out.mkdir(parents=True, exist_ok=True)
    for name, make in PARTS.items():
        part = Part(name)
        make(part)
        occlusion.bake(part)
        print(name, part.save(out / (name + '.glb')))
