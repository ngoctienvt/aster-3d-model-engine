import math
import bmesh

TEXTURE = 2048
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .009
AO_DISTANCE = .28
AO_STRENGTH = .32
FOOTPRINT = (24, 24)
TILE_SPAN = 1.5
MAX_EAVE_OVERHANG = 0


def block(kit, outline, material, bottom=-.024, top=0):
    mesh = bmesh.new()
    base = [mesh.verts.new((*point, bottom)) for point in outline]
    cap = [mesh.verts.new((*point, top(index) if callable(top) else top))
           for index, point in enumerate(outline)]
    mesh.faces.new(base[::-1])
    mesh.faces.new(cap)
    for index in range(len(base)):
        mesh.faces.new((base[index-1], base[index], cap[index], cap[index-1]))
    kit._finish(mesh, 'ql_' + material)


def pillars(kit):
    for broken in (False, True):
        kit.begin('pillar_broken' if broken else 'pillar')
        for center in (-3, 3):
            def pier(radius, low, high, material):
                block(kit, [(center + radius*math.cos(step*math.pi/4), radius*math.sin(step*math.pi/4))
                            for step in range(8)], material, low, high)
            if broken:
                pier(.48, 0, lambda step: .64 + .28*math.cos(step*math.pi/4) + .11*(-1)**step, 'stone_dark')
                continue
            for radius, low, high, material in [(.92, 0, .2, 'stone_dark'), (.81, .2, .4, 'stone'),
                    (.69, .4, .55, 'jade'), (.57, .55, 2.64, 'stone'), (.61, 2.3, 2.4, 'gold'),
                    (.72, 2.64, 2.88, 'jade'), (.86, 2.88, 3.09, 'stone_dark'), (.65, 3.09, 3.24, 'stone')]:
                pier(radius, low, high, material)
            kit.crag((center, 0, 3.24), (.7, .7, .76), 'ql_jade', seed=43)


def arena(kit, beast):
    field, ink, accent = {'deer': ('stone', 'stone_dark', 'jade'),
                          'crane': ('stone_dark', 'jade', 'stone'),
                          'tiger': ('ore', 'iron', 'stone')}[beast]
    def point(step, radius):
        angle = math.tau*step/96
        return radius*math.cos(angle), radius*math.sin(angle)
    kit.begin('floor', cull=False)
    block(kit, [point(step, 3) for step in range(96)], field)
    for step in range(0, 96, 12):
        reach = {'deer': 6.4, 'crane': 5.7, 'tiger': 6.8}[beast]
        block(kit, [point(step, 3.35), point(step+2, 4.6), point(step, reach),
                    point(step-2, 4.6)], ink, bottom=-.012, top=.008)
        block(kit, [point(step, 3.75), point(step+1, 4.6), point(step, reach-.48),
                    point(step-1, 4.6)], accent, bottom=-.006, top=.014)
    for sector in range(0, 96, 12):
        for sign in (-1, 1):
            lengths = {'deer': (8.1, 10.6, 11.3), 'crane': (7.4, 9.1, 10.8), 'tiger': (7., 10.9, 12.3)}[beast]
            for index, length in enumerate(lengths):
                start = sector + sign*(index+1)
                tip = start + sign * {'deer': 1.3, 'crane': 2.7, 'tiger': -.5}[beast]
                block(kit, [point(start, 6.7+index*.37), point((start+tip)*.5+.47, (length+6.7+index*.37)*.5),
                            point(tip, length), point((start+tip)*.5-.47, (length+6.7+index*.37)*.5)], ink, -.016, .009)
    for band, (inner, outer, material) in enumerate([(3, 3.18, ink), (3.18, 7, field), (7, 11, field),
            (11, 14, field), (14, 14.24, ink), (14.24, 16.4, field), (16.4, 16.62, accent),
            (16.62, 17.72, ink), (17.72, 18, 'stone_dark')]):
        if band == 4:
            kit.begin('border', cull=False)
        def edge(step, radius):
            if radius in (14, 14.24):
                phase = step % 12
                offset = {'deer': [0,0,0,.85,.85,.85,1.65,.85,.85,.85,0,0][phase],
                          'crane': .75 - .75*math.cos(math.tau*phase/12),
                          'tiger': [0,0,0,0,0,1.1,.3,1.9,.4,1.2,0,0][phase]}[beast]
                radius -= offset
            return point(step, radius)
        for step in range(96):
            tint = material
            if band == 7 and step % 12 in (0, 11):
                tint = 'gold' if step % 24 in (0, 23) else accent
            if band == 5 and step % 12 in (5, 6) and beast != 'crane':
                tint = accent
            block(kit, [edge(step, inner), edge(step, outer), edge(step+1, outer), edge(step+1, inner)], tint)
    if beast == 'deer':
        pillars(kit)
