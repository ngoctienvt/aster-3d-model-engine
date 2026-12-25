"""Bearded war axe. The origin sits in the grip so it can be attached to a hand."""
import math
from mathutils import Matrix

NAME = 'axe'
TEXTURE = 2048
CAGE = .006
HEAD, GRIP = .80, .24


def blade(u, v):
    top, low = .042 + .075 * u ** 1.8, .042 + .135 * u ** 2.3
    return (.026 + .165 * u + .04 * u * u * (1 - (2 * v - 1) ** 2), HEAD - low + (top + low) * v)


def spike(u, v):
    half = .030 * (1 - u) ** .8 + .0015
    return (-.026 - .115 * u, HEAD + half * (2 * v - 1) - .022 * u * u)


def build(k):
    k.begin('axe', (0, 0, GRIP))

    def blade_half(u, v):
        t = .014 - .009 * min(u / .74, 1) if u < .74 else .005 * (1 - (u - .74) / .26) + .0005
        if k.hi and u < .74:
            rim = min(v, 1 - v, (.74 - u) * .8)
            t -= .0016 * max(0, 1 - abs(rim - .13) / .022) if u > .2 else 0
        return t
    # Forged body and honed edge are separate so the edge can be bright steel.
    k.sheet(lambda u, v: blade(u * .8, v), lambda u, v: blade_half(u * .8, v), 'iron', (80, 90), (6, 12))
    k.sheet(lambda u, v: blade(.8 + u * .2, v), lambda u, v: blade_half(.8 + u * .2, v), 'steel', (24, 90), (2, 12))
    k.sheet(spike, lambda u, v: .013 * (1 - u) + .0008, 'iron', (40, 16), (6, 2))
    k.slab((0, 0, HEAD), (.062, .046, .112), 'iron', .005)
    k.rod((0, 0, .44), (0, 0, 1), .0155, .84, 'wood_z')
    k.rod((0, 0, HEAD + .064), (0, 0, 1), .021, .018, 'brass', .004)
    k.rod((0, 0, HEAD + .078), (0, 0, 1), .017, .022, 'iron', .007)
    k.rod((0, 0, HEAD - .064), (0, 0, 1), .021, .016, 'brass', .004)
    for s in (-1, 1):
        k.slab((0, s * .0155, HEAD - .15), (.017, .008, .17), 'iron', .002)
        for z in (.10, .15, .20):
            k.rivet((0, s * .0195, HEAD - z - .01), (0, s, 0), 'brass', .0045)
        k.slab((0, s * .0235, HEAD), (.034, .007, .034), 'brass', .002, turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))
        for x in (-.022, .022):
            for z in (-.044, .044):
                k.rivet((x, s * .023, HEAD + z), (0, s, 0), 'iron', .0045)
    if k.hi:
        for i in range(21):
            k.rod((0, 0, .086 + i * .0148), (.16, .05, 1), .0192, .0175, 'leather', .004)
    else:
        k.rod((0, 0, .234), (0, 0, 1), .0195, .316, 'leather')
    for z in (.072, .396):
        k.rod((0, 0, z), (0, 0, 1), .0222, .014, 'brass', .004)
    k.rod((0, 0, .032), (0, 0, 1), .0235, .064, 'iron', .008)
