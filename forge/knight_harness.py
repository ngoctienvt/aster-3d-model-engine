"""Heavy knight: helm, gauntlets, leg plates and sabatons. Same plates, colours and light as the upper body."""
import numpy as np
from shape import rgb, vec, grid, loft, surface, tube, path, smooth, mix, clip, unit, oval, profile, sin, cos, pi, TAU, SIDES
from anatomy import LEGS
from armour import wrap
from ornament import blade
from plate import plate, facet, both, dome, OLD_GOLD, SILVER, SHINE, DARK, DEEP, HIDE
from rig import limb

SOOT = '2a2531'


def helm(obj):
    # Padded hood: fills the gap between the face and the steel, so no scalp or ear shows.
    u, v = grid(72, 28)
    k = 2 * u - 1
    a = pi + k * (pi - .82 + .16 * (1 - v))
    y = 149.6 + 16.5 * v
    bulge = 1 - .16 * smooth((156 - y) / 8)
    surface(obj, vec(10.7 * bulge * sin(a), y, 10.9 * bulge * cos(a) - .4), mix(DEEP, SOOT, .5 + .3 * cos(a * 14)), 'Head', 'cloth')
    # Cheeks and neck: one plate, open at the face, flared behind.
    u, v = grid(288, 160)
    k = 2 * u - 1
    back = smooth((abs(abs(k) - 1) - .45) / .5)
    a = pi + k * (pi - (.94 - .3 * (1 - v) ** 1.5))
    low = 148.3 + 1.6 * back - 1.8 * smooth((abs(k) - .55) / .4)
    y = low + (166.2 - low) * v
    flare = 2.8 * back * (1 - v) ** 2.2
    pinch = 1 - .13 * smooth((156.5 - y) / 9) * smooth((abs(k) - .4) / .5)
    p = vec((11.5 + .6 * flare) * pinch * sin(a), y, (12.1 + flare) * cos(a) - .4)
    plate(obj, p, 'Head', p * [0, 1, 0] + [0, 0, -.4], .7, .35, 1.2, .3, step=1.2, creases=(.5,), trim=OLD_GOLD)
    # Skull: a ring that closes under the crest.
    u, v = grid(288, 160)
    a = (u - .5) * TAU
    e = .19 - .06 * cos(a) + 1.24 * v
    p = vec(12.4 * cos(e) * sin(a), 162.2 + 14.6 * sin(e), 13.4 * cos(e) * cos(a) - .5)
    keel = clip(1 - abs(sin(a)) / .42, 0, 1) ** 2 * smooth(v / .3)
    p += unit(p - [0, 162.2, -.5]) * (1.3 * keel)[..., None]
    plate(obj, p, 'Head', np.array([0, 162.2, -.5]), .85, .35, 1.7, .34, step=1.2, creases=(.5,), rivets=5.5, closed=True)
    # Visor, pushed up: built in its closed place, then turned about the temples.
    u, v = grid(240, 120)
    k = 2 * u - 1
    a = k * 1.5
    y = -5.4 + 10.6 * v + 1.6 * abs(k) ** 2 * (1 - 2 * v)
    snout = 3.4 * clip(1 - abs(k) / .75, 0, 1) ** 1.5 * (1 - .55 * v)
    p = vec(13.7 * sin(a), y, 14.8 * cos(a) + snout)
    turn = 1.02
    lift = np.array([[1, 0, 0], [0, cos(turn), sin(turn)], [0, -sin(turn), cos(turn)]])
    pivot = np.array([0, 162.6, -.2])

    def raised(q):
        return q @ lift.T + pivot

    plate(obj, raised(p), 'Head', raised(p * [0, 1, 0]), .75, .35, 1.2, .3, step=1.1, creases=(.5,), trim=OLD_GOLD)
    for s in SIDES:
        # Eye slit and breaths, let into the visor as dark strips with a bright lower lip.
        for h, r0, r1, thick in ((2.5, .1, .62, .5), (-.6, .16, .36, .24), (-2.3, .16, .34, .24)):
            row = np.argmin(abs(y[:, 120] - h))
            pick = np.linspace(120 + s * r0 * 120, 120 + s * r1 * 120, 14).round().astype(int)
            line = p[row, pick] + unit(p[row, pick] * [1, 0, 1]) * .52
            tube(obj, raised(line), thick, SOOT, 'Head', 'ink', 6, front=(0, 1, 0))
        # Hinge.
        oval(obj, [s * 13.5, 162.4, -.2], [1.3, 1.9, 1.9], OLD_GOLD, 'Head', 'gold', 14, 8)
        oval(obj, [s * 14.6, 162.4, -.2], [.5, .8, .8], SHINE, 'Head', 'plate', 10, 6)
    # Socket and horsehair plume.
    ring = [(174.6, 2.9, 2.9, -2.4), (176.2, 2.2, 2.2, -2.7), (178., 1.5, 1.5, -3.1), (179.4, 2.1, 2.1, -3.5)]
    loft(obj, ring, OLD_GOLD, 'Head', 'gold', 14, 8)
    for i in range(13):
        t = (i / 12 - .5) * 2
        side, far = 1.9 * t, 1 - .35 * t * t
        tone = rgb('c02a3a') * (.7 + .3 * (i % 3) / 2)
        blade(obj, [(.3 * t, 178.6, -3.4, .5), (side, 184.6 * 1. - 1.2 * abs(t), -7.2, 1.5), (1.5 * side, 183.2 - 2. * abs(t), -15. * far - 1, 1.9),
                    (1.9 * side, 172.5 - 2 * abs(t), -21.5 * far - 1, 1.7), (1.6 * side, 160.5 + 5 * abs(t), -21.4 * far - 1.5, .05)],
              tone, 'Head', (1, 0, .1 * t), 'cloth', 8, 14)


def gauntlet(obj, s):
    """Fingers are single tubes with stepped rings: they read as sliding lames and still follow the grip shapes."""
    bind = 'Wrist' + ('L' if s == 1 else 'R')
    palm = [(77.3, 1.95, 3.8, 3.5, 26.84 * s), (80, 2.35, 4.3, 3.66, 26.76 * s), (83.18, 2.4, 3.8, 3.15, 26.4 * s), (88.6, 2.7, 2.9, 2.5, 26.0 * s)]
    loft(obj, palm, HIDE, bind, 'leather', 20, 10)
    for i, (z, long) in enumerate([(6.1, 6.9), (4.26, 7.57), (2.32, 7.13), (.64, 5.7), (7.06, 3.4)]):
        if i == 4:
            keys = [(25.8 * s, 84., 4.2, 1.45), (25.24 * s, 82., 6.2, 1.5), (24.7 * s, 80., 7.35, 1.3), (24.3 * s, 77.75, 7.89, 1.08), (23.9 * s, 76.6, 8.05, .1)]
        else:
            y = 79.23 - .21 * i
            keys = [(s * 26.97, y + 1.2, z, 1.2), (s * 27.12, y - 1, z, 1.24), (s * (26.81 - i * .21), y - long * .56, z + .22, 1.17),
                    (s * (26.02 - i * .32), y - long + .72, z + .41, .95), (s * (25.3 - i * .34), y - long - .25, z + .55, .1)]
        g = path(keys, 18)
        step = (np.arange(19) % 5) / 4
        radius = g[:, 3] * (.93 + .17 * step)
        tone = mix(DARK, SILVER, clip(step * 1.6 + .1, 0, 1))
        obj.fingers.append((s, i, len(obj.surfaces['plate'])))
        tube(obj, g[:, :3], radius, tone[:, None, :], bind, 'plate', 9 if i == 4 else 8)
    # Back of the hand in three short lames, knuckles last.
    for lo, hi, pad in ((84.3, 88.8, 1.0), (81.2, 85.4, .85), (78.3, 82.2, .7)):
        u, v = grid(96, 40)
        k = 2 * u - 1
        a = s * (pi / 2 + k * 1.28)
        y = lo + .55 * abs(k) + (hi - lo) * v
        rx, rz, z, x = profile(palm, y)
        p = vec(x + (rx + pad) * sin(a), y, z + (rz + pad) * cos(a))
        plate(obj, p, bind, p * [0, 1, 0] + [s * 26.2, 0, 3.3], .42, .2, .55, .14, step=.8, creases=(.5,), mat='plate')


def legs(obj):
    for s in SIDES:
        side = 'L' if s == 1 else 'R'
        bind = limb(s, True)
        u, v = grid(40, 60)
        p = wrap(LEGS, s, (u - .5) * TAU, 11 + 86 * v, .55)
        surface(obj, p, mix(SOOT, '4a3340', .4 + .4 * smooth(abs(cos((u - .5) * TAU * 6)) / .5)), bind, 'cloth', wrap=True)
        # Thigh: one closed plate, and a second lame above the knee.
        for lo, hi, a0, b0, cut in ((59., 84., 1.2, 1.1, 2.4), (54.2, 62., 1.75, 1.3, 1.6)):
            u, v = grid(256, 140)
            a = s * pi + (u - .5) * TAU + pi
            y = lo + (hi - lo) * v + cut * cos(a) * smooth(cos(a) + .4) * (1 - v)
            p = wrap(LEGS, s, a, y, a0 + (b0 - a0) * v + .55 * smooth((.14 - v) / .14))
            keel = clip(1 - abs(np.arctan2(sin(a), cos(a))) / .5, 0, 1) ** 2
            p[..., 2] += .9 * keel
            plate(obj, p, bind, p.mean(1, keepdims=True), .65, .3, 1.1, .26, creases=(.5,), rivets=6. if lo < 58 else 0,
                  trim=OLD_GOLD if lo > 58 else None, closed=True)
        # Knee cup and its side wing.
        knee = both('Knee' + side, 'Thigh' + side, .5)
        c = np.array([10.95 * s, 49.6, 1.3])
        u, v = grid(180, 160)
        k = 2 * u - 1
        p = dome(s, (10.95, 49.6, 1.3), (6.6, 7.2, 7.6), pi / 2 + k * 1.5, -.95 + 1.95 * v)
        p[..., 2] += 1.5 * clip(1 - abs(k) / .4, 0, 1) ** 2 * clip(1 - abs(2 * v - 1), 0, 1) ** .5
        plate(obj, p, knee, c, .85, .4, 1.3, .32, step=1.2, creases=(.5,), trim=OLD_GOLD)
        u, v = grid(160, 160)
        k, m = 2 * u - 1, 2 * v - 1
        y, z = 5.4 * m * np.sqrt(1 - k * k / 2), 5.8 * k * np.sqrt(1 - m * m / 2)
        rise = 1.8 * (1 - (y * y + z * z) / 34) + .8 * clip(1 - abs(k) / .5, 0, 1) ** 2
        plate(obj, vec(s * (10.95 + 6.3 + rise), 49.6 + y, .6 + z), knee, c, .6, .3, .9, .25, step=1.1, creases=(.5,))


def boots(obj):
    for s in SIDES:
        bind, foot = limb(s, True), 'Foot' + ('L' if s == 1 else 'R')
        # Leather shoe and sole under the steel.
        sole = [(0, 4.1, 9.8, 4.94, 13.2 * s), (.5, 4.45, 10.6, 4.94, 13.2 * s), (1.7, 4.5, 10.7, 4.94, 13.2 * s), (2.1, 4.35, 10.4, 4.94, 13.2 * s)]
        loft(obj, sole, SOOT, foot, 'leather', 28)
        oval(obj, [13.2 * s, .32, 4.94], [4.13, .34, 9.96], SOOT, foot, 'leather', 18, 7)
        shoe = [(1.97, 4.22, 10.3, 4.94, 13.2 * s), (3.66, 4.3, 10.1, 4.95, 13.21 * s), (5.07, 4.2, 9.2, 4.25, 13.21 * s), (6.72, 3.9, 6.8, 2.21, 13.2 * s),
                (8.16, 3.67, 4.94, .6, 13.15 * s), (10.51, 3.66, 4.29, -.02, 13.11 * s), (15.3, 3.6, 4.2, -.4, 12.8 * s)]
        loft(obj, shoe, HIDE, bind, 'leather', 28, 14)
        # Shin and calf in one tube, wider at the knee.
        u, v = grid(256, 160)
        a = (u - .5) * TAU
        y = 13.2 + 31.6 * v + (1.8 * v - 1.6 * (1 - v)) * cos(a) * (cos(a) > 0)
        p = wrap(LEGS, s, a, y, .95 + 1.0 * smooth((v - .82) / .18) + .9 * smooth((.13 - v) / .13))
        p[..., 2] += 1.1 * clip(1 - abs(a) / .5, 0, 1) ** 2 * smooth(v / .1)
        plate(obj, p, bind, p.mean(1, keepdims=True), .7, .32, 1.3, .3, creases=(.5,), trim=OLD_GOLD, closed=True)
        # Sabaton: hoops across the foot, toe first; each later one lies over the one in front.
        front = np.array([4.4, 5.6, 9.2, 12.6, 14.6, 16.2])
        height = np.interp
        for i, (z0, z1) in enumerate(((10.2, 16.6), (7.6, 11.6), (5.2, 9.), (2.9, 6.6))):
            u, v = grid(160, 60)
            k = 2 * u - 1
            z = z1 + (z0 - z1) * v - (1.3 if i else 0) * abs(k) ** 2
            wide = 4.75 - (2.7 * smooth((z - 10.5) / 6.2) if i == 0 else 0) + .12 * i
            tall = height(z, front, [11.2, 9.2, 7.6, 6.3, 4.9, 3.]) + .15 * i
            t = k * 1.5
            p = vec(s * 13.2 + wide * np.sign(sin(t)) * abs(sin(t)) ** .8, 1.3 + (tall - 1.3) * cos(t) ** .75, z)
            p[..., 1] += .5 * clip(1 - abs(k) / .4, 0, 1) ** 2
            plate(obj, p, foot, p * [0, 0, 1] + [s * 13.2, 1.5, 0], .5, .25, .8, .2, step=1., creases=(.5,), trim=OLD_GOLD if i == 0 else None)
        # Heel cup.
        u, v = grid(160, 80)
        k = 2 * u - 1
        a = pi + k * 1.35
        y = 1.2 + (9.6 - 1.5 * abs(k)) * v
        rx, rz, z, x = profile(shoe, np.maximum(y, 1.97))
        p = vec(x + (rx + .55) * sin(a), y, z + (rz + .55) * cos(a))
        plate(obj, p, foot, p * [0, 1, 0] + [s * 13.2, 0, 2.], .5, .25, .9, .2, step=1.1, creases=(.5,))
        # Spur of gold at the ankle, the one ornament below the knee.
        facet(obj, np.array([[[s * 17.3, 8.6, -1.6], [s * 17.3, 8.6, 1.4]], [[s * 17.9, 10.4, -.1], [s * 17.9, 10.4, -.1]]]), OLD_GOLD, foot, 'gold', np.array([s * 13., 8, 0]))
