"""Unembroidered field garments and a filled gathering basket."""
import numpy as np
from armour import LEGS, wrap
from ink_hair import RIBBON, RIBBON_DEEP, strip, sway
from ink_outfits import _sleeves
from ink_props_lib import prop_herb_basket, BAMBOO
from ink_robe import gown, hang, plain, IVORY, IVORY_SHADE
from rig import CORE, limb
from shape import SIDES, TAU, grid, mix, sin, cos, surface, vec, smooth, tube


def sleeves(obj):
    _sleeves(obj, y_low=101., flare=1.55, droop=11., cuff_gold=False, cuff_band=RIBBON)


def skirt(obj):
    across, rise = grid(32, 42)
    angle = TAU * across
    height = 11. + 87. * rise
    fullness = smooth((height - 16.) / 8.) * smooth((80. - height) / 36.)
    for side in SIDES:
        pad = .92 + fullness * (4.6 + .55 * sin(6 * angle + height * .09))
        leg = wrap(LEGS, side, angle, height, pad)
        surface(obj, leg, mix('20292b', '364345', .5 + .3 * cos(3 * angle)),
                limb(side, True), 'ink-cloth', plain(leg), wrap=True)
    for start, span, hem, gap, shade in [(-np.pi, TAU, 43., .45, IVORY_SHADE),
                                         (.48, TAU - .96, 51., 1.35, IVORY),
                                         (-.55, .76, 38., 1.95, RIBBON),
                                         (-.45, .63, 45., 2.95, IVORY)]:
        across, rise = grid(52 if span > 4 else 12, 22)
        angle = start + span * across
        low = hem + 3 * sin(angle * 3 + .4) + 2 * cos(angle * 5)
        height = low + (105. - low) * rise
        panel = gown(angle, height, gap=gap * (1 - rise ** 4), flare=1.58, sway=1.3)
        surface(obj, panel, shade, hang, 'ink-cloth', vec(23 + across, rise * 3), wrap=span == TAU)

    across, rise = grid(4, 10)
    for index in range(7):
        side = 1 if index % 2 else -1
        height = 48 + index * 3.1 + 6 * rise
        angle = -.16 + side * .18 * rise + .054 * (2 * across - 1) * (.01 + sin(np.pi * rise))
        panel = gown(angle, height, gap=3.32, flare=1.58, sway=1.3)
        surface(obj, panel, RIBBON, hang, 'ink-cloth', plain(panel), flip=False)
    height = 46 + 23 * rise
    stem = gown(-.17 + .02 * across, height, gap=3.35, flare=1.58, sway=1.3)
    surface(obj, stem, RIBBON_DEEP, hang, 'ink-cloth', plain(stem))


def shoes(obj):
    for side in SIDES:
        center = side * 13.2
        foot = 'Foot' + ('L' if side == 1 else 'R')
        across, rise = grid(28, 1)
        angle = TAU * across
        sole = vec(center + 4 * rise * sin(angle), 0 * rise, 4.9 + 9.9 * rise * cos(angle))
        surface(obj, sole, '584739', foot, 'ink-cloth', plain(sole), wrap=True)
        for keys, color, bind in [([(0,4,9.9,4.9,center),(.35,4.35,10.5,4.9,center),
                                    (1.8,4.4,10.6,4.9,center)], 'cfba96', foot),
                                  ([(1.7,4.32,10.5,4.9,center),(3.4,4.3,10.2,4.9,center),
                                    (5.2,4.15,9,4,center),(7.2,3.95,6.6,1.9,13.18*side),
                                    (8,3.95,5.8,1,13.15*side)], '263334', limb(side, True)),
                                  ([(7.8,3.94,5.7,1,13.15*side),(10,3.88,4.9,.2,13.1*side),
                                    (15,3.92,4.65,-.3,12.8*side)], IVORY_SHADE, limb(side, True))]:
            across, rise = grid(28, len(keys)-1)
            angle = TAU * across
            height, width, depth, offset, axis = np.array(keys).T[:, :, None]
            shoe = vec(axis + width*sin(angle), height + 0*rise, offset + depth*cos(angle))
            surface(obj, shoe, color, bind, 'ink-cloth', plain(shoe), wrap=True)


def ties(obj):
    for side in SIDES:
        points = [(0,174,-6),(side*4,172,-9),(side*8,165,-12),
                  (side*10,157,-13),(side*12,149+side*2,-14)]
        strip(obj, points, .95, lambda pos, along: np.broadcast_to((side*.5,.05,-.86),pos.shape).copy(),
              sway, RIBBON, RIBBON_DEEP, m=26, cut=side)


def basket(obj):
    prop_herb_basket(obj)
    angle = np.linspace(0, TAU, 41)
    tube(obj, vec(12.7*sin(angle), 134+0*angle, -21.5+9.9*cos(angle)), .95, BAMBOO, CORE, 'ink-prop', 8, front=(0,1,0))
    across, rise = grid(4, 9)
    for index in range(23):
        azimuth = index * 2.4
        radial = np.array([sin(azimuth), 0., cos(azimuth)])
        tangent = np.array([cos(azimuth), 0., -sin(azimuth)])
        reach = 6 + index % 5 * 3.4
        width = (across * 2 - 1) * (2.1 + index % 3 * .6) * (.025 + sin(np.pi*rise)**.8)
        blade = np.array([0.,128.,-23.]) + radial * (reach * (.22 + .78 * rise**1.5))[...,None] + tangent * width[...,None]
        blade[...,1] += (33 - reach*.8 + index%4)*rise + 5*sin(np.pi*rise) - .45*abs(width)
        color = mix('27492e', ['93b858','66a55b','b2c966'][index%3], rise*.8 + .15*across)
        for reverse in (False, True):
            surface(obj, blade, color, CORE, 'ink-prop', plain(blade), flip=reverse)
