"""Procedural source materials. Each exposes colour, metallic and roughness for baking."""
import bpy


class Graph:
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.t = self.mat.node_tree
        self.t.nodes.clear()

    def node(self, kind, inputs=None, **props):
        n = self.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, op, a, b=0., clamp=False):
        n = self.node('Math', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def mix(self, fac, a, b, blend='MIX'):
        n = self.node('Mix', data_type='RGBA', blend_type=blend)
        for i, v in ((0, fac), (6, a), (7, b)):
            self.put(n.inputs[i], v)
        return n.outputs[2]

    def ramp(self, fac, stops):
        n = self.node('ValToRGB', {'Fac': fac})
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for item, (p, c) in zip(e, stops):
            item.position = p
            item.color = c if len(c) == 4 else (*c, 1)
        return n.outputs[0]

    def noise(self, vec, scale, detail=5., rough=.55):
        return self.node('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0]

    def piece(self):
        return self.node('Attribute', attribute_name='piece').outputs['Fac']

    def place(self, scale=(1, 1, 1)):
        """Object coordinates with a random offset per piece."""
        shift = self.math('MULTIPLY', self.piece(), 40.)
        add = self.node('VectorMath', operation='ADD')
        self.put(add.inputs[0], self.node('TexCoord').outputs['Object'])
        self.put(add.inputs[1], shift)
        mul = self.node('VectorMath', operation='MULTIPLY')
        self.put(mul.inputs[0], add.outputs[0])
        mul.inputs[1].default_value = scale
        return mul.outputs[0]

    def edges(self, radius):
        """1 on convex or concave edges, 0 on flat areas."""
        dot = self.node('VectorMath', operation='DOT_PRODUCT')
        self.put(dot.inputs[0], self.node('Bevel', {'Radius': radius}, samples=8).outputs[0])
        self.put(dot.inputs[1], self.node('NewGeometry').outputs['Normal'])
        return self.math('MULTIPLY', self.math('SUBTRACT', 1., dot.outputs['Value']), 7., True)

    def dirt(self, distance):
        ao = self.node('AmbientOcclusion', {'Distance': distance}, samples=16).outputs['AO']
        return self.math('SUBTRACT', 1., ao, True)

    def finish(self, color, metallic, rough, height, strength, distance):
        bump = self.node('Bump', {'Height': height, 'Strength': strength, 'Distance': distance})
        bsdf = self.node('BsdfPrincipled', {'Base Color': color, 'Metallic': metallic, 'Roughness': rough,
                                            'Normal': bump.outputs[0]})
        out = self.node('OutputMaterial', {'Surface': bsdf.outputs[0]})
        emit = self.node('Emission')
        # Roughness and metallic share one pass, already in glTF channel order.
        surface = self.node('CombineColor', {'Red': 1., 'Green': rough, 'Blue': metallic}).outputs[0]
        def show(channel):
            if channel is None:
                self.t.links.new(bsdf.outputs[0], out.inputs[0])
                return
            for link in list(emit.inputs[0].links):
                self.t.links.remove(link)
            self.put(emit.inputs[0], {'color': color, 'surface': surface}[channel])
            self.t.links.new(emit.outputs[0], out.inputs[0])
        return self.mat, show


def wood(name, axis):
    g = Graph(name)
    stretch = [26., 26., 26.]
    stretch[axis] = 1.6
    grain = g.noise(g.place(stretch), 1., 7., .62)
    fibre = [170., 170., 170.]
    fibre[axis] = 5.
    fine = g.noise(g.place(fibre), 1., 3.)
    color = g.ramp(grain, [(.28, (.050, .021, .009)), (.48, (.155, .068, .027)), (.72, (.30, .150, .062))])
    tint = g.math('ADD', g.math('MULTIPLY', g.piece(), .55), .68)
    color = g.node('HueSaturation', {'Color': color, 'Value': tint, 'Saturation': .93}).outputs[0]
    color = g.mix(g.math('MULTIPLY', fine, .35), color, (.04, .018, .009, 1))
    worn = g.math('MULTIPLY', g.edges(.006), g.ramp(g.noise(g.place(), 14.), [(.38, (0, 0, 0)), (.62, (1, 1, 1))]))
    color = g.mix(g.math('MULTIPLY', worn, .6), color, (.42, .25, .125, 1))
    color = g.mix(g.math('MULTIPLY', g.dirt(.035), .85, True), color, (.012, .007, .005, 1))
    rough = g.math('ADD', .56, g.math('MULTIPLY', grain, .32), True)
    height = g.math('ADD', g.math('MULTIPLY', grain, .75), g.math('MULTIPLY', fine, .25))
    return g.finish(color, 0., rough, height, .75, .0045)


def metal(name, base, shine, rust, rough, dents):
    g = Graph(name)
    cloud = g.noise(g.place(), 11.)
    pits = g.noise(g.place(), 75., 4.)
    edge = g.math('MULTIPLY', g.edges(.004), g.math('ADD', cloud, .35), True)
    dirt = g.dirt(.02)
    spots = g.ramp(g.math('ADD', g.math('MULTIPLY', cloud, .75), g.math('MULTIPLY', dirt, .45)),
                   [(.47, (0, 0, 0)), (.60, (1, 1, 1))])
    spots = g.math('MULTIPLY', spots, rust[3])
    color = g.mix(cloud, tuple(c * .7 for c in base) + (1,), base + (1,))
    color = g.mix(spots, color, rust[:3] + (1,))
    color = g.mix(edge, color, shine + (1,))
    color = g.mix(g.math('MULTIPLY', dirt, .7, True), color, (.015, .011, .009, 1))
    metallic = g.math('SUBTRACT', 1., g.math('MULTIPLY', spots, .75), True)
    r = g.math('ADD', rough, g.math('MULTIPLY', pits, .22))
    r = g.math('ADD', r, g.math('MULTIPLY', spots, .28))
    r = g.math('SUBTRACT', r, g.math('MULTIPLY', edge, .16), True)
    hammered = g.node('TexVoronoi', {'Vector': g.place(), 'Scale': 62.}, feature='SMOOTH_F1').outputs[0]
    height = g.math('ADD', g.math('MULTIPLY', hammered, dents), g.math('MULTIPLY', pits, .3))
    return g.finish(color, metallic, r, height, .55, .0028)


def leather(name, base):
    g = Graph(name)
    cloud, pores = g.noise(g.place(), 24.), g.noise(g.place(), 260., 3.)
    color = g.mix(cloud, tuple(c * .55 for c in base) + (1,), base + (1,))
    worn = g.math('MULTIPLY', g.edges(.003), cloud, True)
    color = g.mix(worn, color, tuple(min(1, c * 2.6) for c in base) + (1,))
    color = g.mix(g.math('MULTIPLY', g.dirt(.008), .85, True), color, (.008, .005, .004, 1))
    rough = g.math('ADD', .46, g.math('MULTIPLY', pores, .3), True)
    return g.finish(color, 0., rough, pores, .4, .0012)


def library():
    void = Graph('void')
    mats = {
        'wood_x': wood('wood_x', 0), 'wood_y': wood('wood_y', 1),
        'wood_z': wood('wood_z', 2), 'leather': leather('leather', (.17, .062, .028)),
        'iron': metal('iron', (.20, .205, .22), (.62, .62, .64), (.17, .062, .024, .7), .36, .8),
        'steel': metal('steel', (.46, .47, .50), (.86, .87, .90), (.16, .09, .05, .25), .20, .12),
        'brass': metal('brass', (.74, .43, .13), (.98, .74, .36), (.10, .075, .035, .55), .22, .25),
        'void': void.finish((.003, .003, .003, 1), 0., .95, 0., 0., .001),
    }
    mats.update(ink_library())
    return mats


# ── Ink-wash (Thủy Mặc) stylized materials for scenery props ────────────────

def _ink_grade(g, color, edge_r=.016, edge_amt=.48, ao_dist=.18, ao_amt=.58,
               top_lift=.10, bot_shade=.16, ink_col=(.030, .028, .034, 1.)):
    """Add hand-painted top/bottom directional wash, subtle ink edge contour, and crevice AO."""
    nz = g.node('SeparateXYZ', {'Vector': g.node('NewGeometry').outputs['Normal']}).outputs['Z']
    top_f = g.ramp(nz, [(.15, (0, 0, 0)), (.85, (1, 1, 1))])
    bot_f = g.ramp(nz, [(-.85, (1, 1, 1)), (-.05, (0, 0, 0))])
    # Warm gentle sky highlight on top faces, cool charcoal shade underneath.
    lit = g.mix(g.math('MULTIPLY', top_f, top_lift, True), color, (.98, .96, .88, 1.), 'ADD')
    shaded = g.mix(g.math('MULTIPLY', bot_f, bot_shade, True), lit, (.06, .065, .085, 1.))
    if edge_amt > 0:
        edge = g.ramp(g.edges(edge_r), [(.22, (0, 0, 0)), (.72, (1, 1, 1))])
        shaded = g.mix(g.math('MULTIPLY', edge, edge_amt, True), shaded, ink_col)
    if ao_amt > 0:
        dirt = g.dirt(ao_dist)
        shaded = g.mix(g.math('MULTIPLY', dirt, ao_amt, True), shaded, ink_col)
    return g.finish(shaded, 0., .92, 0., 0., .001)


def _ground_moss(g, color, height=.42, strength=.65):
    """Blend soft olive-sage moss near Z=0 so props sit naturally on cobblestone and grass."""
    z = g.node('SeparateXYZ', {'Vector': g.node('TexCoord').outputs['Object']}).outputs['Z']
    patch = g.noise(g.place((2.4, 2.4, 2.4)), 1., 4., .55)
    z_noisy = g.math('ADD', z, g.math('MULTIPLY', g.math('SUBTRACT', patch, .5), height * .9))
    mask = g.ramp(z_noisy, [(0., (1, 1, 1)), (height * .55, (.65, .65, .65)), (height, (0, 0, 0))])
    moss = g.ramp(patch, [(.30, (.085, .135, .052)), (.72, (.165, .235, .090))])
    return g.mix(g.math('MULTIPLY', mask, strength, True), color, moss)


def ink_wood(name, dark=(.068, .036, .020), mid=(.155, .084, .044), light=(.245, .140, .074), axis=2):
    g = Graph(name)
    stretch = [7.5, 7.5, 7.5]
    stretch[axis] = .9
    grain = g.noise(g.place(stretch), 1., 4., .52)
    wash = g.noise(g.place((1.8, 1.8, 1.8)), 1., 3., .5)
    fac = g.math('ADD', g.math('MULTIPLY', grain, .65), g.math('MULTIPLY', wash, .35), True)
    color = g.ramp(fac, [(.28, dark), (.46, mid), (.70, light)])
    tint = g.math('ADD', g.math('MULTIPLY', g.piece(), .22), .89)
    color = g.node('HueSaturation', {'Color': color, 'Value': tint, 'Saturation': .96}).outputs[0]
    return _ink_grade(g, color, edge_r=.015, edge_amt=.46, ao_dist=.18, ao_amt=.58, top_lift=.06)


def ink_stone(name, dark=(.255, .248, .210), mid=(.415, .402, .342), light=(.545, .528, .455), moss_h=.45):
    g = Graph(name)
    broad = g.noise(g.place((1.6, 1.6, 1.6)), 1., 4., .55)
    speck = g.noise(g.place((6.5, 6.5, 6.5)), 1., 3., .50)
    fac = g.math('ADD', g.math('MULTIPLY', broad, .72), g.math('MULTIPLY', speck, .28), True)
    color = g.ramp(fac, [(.28, dark), (.48, mid), (.74, light)])
    tint = g.math('ADD', g.math('MULTIPLY', g.piece(), .18), .91)
    color = g.node('HueSaturation', {'Color': color, 'Value': tint, 'Saturation': .95}).outputs[0]
    if moss_h > 0:
        color = _ground_moss(g, color, height=moss_h, strength=.58)
    return _ink_grade(g, color, edge_r=.020, edge_amt=.44, ao_dist=.20, ao_amt=.45, top_lift=.08)


def ink_tile(name, dark=(.028, .058, .062), mid=(.068, .132, .130), light=(.128, .215, .205)):
    g = Graph(name)
    wash = g.noise(g.place((2.5, 2.5, 2.5)), 1., 4., .52)
    patina = g.noise(g.place((5.5, 5.5, 5.5)), 1., 3., .5)
    fac = g.math('ADD', g.math('MULTIPLY', wash, .68), g.math('MULTIPLY', patina, .32), True)
    color = g.ramp(fac, [(.26, dark), (.50, mid), (.75, light)])
    tint = g.math('ADD', g.math('MULTIPLY', g.piece(), .20), .90)
    color = g.node('HueSaturation', {'Color': color, 'Value': tint, 'Saturation': .96}).outputs[0]
    # Subtle pale dusty celadon on tile crowns + crisp dark ink in tile valleys.
    return _ink_grade(g, color, edge_r=.018, edge_amt=.42, ao_dist=.16, ao_amt=.68, top_lift=.08, bot_shade=.22)


def ink_cloth(name, dark, mid, light):
    g = Graph(name)
    wash = g.noise(g.place((1.8, 1.8, 1.8)), 1., 4., .52)
    weave = g.noise(g.place((18., 18., 18.)), 1., 2., .45)
    fac = g.math('ADD', g.math('MULTIPLY', wash, .80), g.math('MULTIPLY', weave, .20), True)
    color = g.ramp(fac, [(.28, dark), (.52, mid), (.78, light)])
    return _ink_grade(g, color, edge_r=.014, edge_amt=.32, ao_dist=.18, ao_amt=.48, top_lift=.06, bot_shade=.20)


def ink_bark(name, dark=(.048, .033, .022), mid=(.135, .094, .060), light=(.225, .162, .105), moss_h=0.72):
    g = Graph(name)
    furrow = g.noise(g.place((8.5, 8.5, 1.1)), 1., 5., .62)
    broad = g.noise(g.place((1.8, 1.8, 0.7)), 1., 3., .50)
    fac = g.math('ADD', g.math('MULTIPLY', furrow, .70), g.math('MULTIPLY', broad, .30), True)
    color = g.ramp(fac, [(.30, dark), (.52, mid), (.74, light)])
    if moss_h > 0:
        color = _ground_moss(g, color, height=moss_h, strength=.48)
    return _ink_grade(g, color, edge_r=.035, edge_amt=.46, ao_dist=.35, ao_amt=.58, top_lift=.06)


def ink_bamboo(name):
    g = Graph(name)
    pos = g.node('TexCoord').outputs['Object']
    z = g.node('SeparateXYZ', {'Vector': pos}).outputs['Z']
    # Subtle horizontal bamboo node bands every ~0.55 m along culm height.
    ring = g.math('SINE', g.math('MULTIPLY', z, 11.4))
    wash = g.noise(g.place((4.0, 4.0, 1.2)), 1., 3., .5)
    fac = g.math('ADD', g.math('MULTIPLY', wash, .75), g.math('MULTIPLY', ring, .25), True)
    color = g.ramp(fac, [(.26, (.058, .135, .062)), (.52, (.148, .275, .112)), (.78, (.255, .395, .175))])
    color = _ground_moss(g, color, height=.55, strength=.45)
    return _ink_grade(g, color, edge_r=.015, edge_amt=.35, ao_dist=.20, ao_amt=.48, top_lift=.08)


def ink_cliff(name):
    g = Graph(name)
    # Stratified shanshui mountain crag: rich medium-slate limestone with diagonal ink strata & mossy shelves!
    strata = g.noise(g.place((1.6, 1.6, 4.2)), 1., 5., .60)
    broad = g.noise(g.place((0.7, 0.7, 0.7)), 1., 3., .52)
    fac = g.math('ADD', g.math('MULTIPLY', strata, .65), g.math('MULTIPLY', broad, .35), True)
    color = g.ramp(fac, [(.26, (.058, .064, .060)), (.52, (.138, .145, .128)), (.78, (.235, .238, .205))])
    # Rich painterly olive-jade moss blankets on upward-facing crag ledges (normal.z > 0.48).
    nz = g.node('SeparateXYZ', {'Vector': g.node('NewGeometry').outputs['Normal']}).outputs['Z']
    ledge = g.ramp(g.math('ADD', nz, g.math('MULTIPLY', g.math('SUBTRACT', broad, .5), .35)),
                   [(.48, (0, 0, 0)), (.78, (1, 1, 1))])
    moss = g.ramp(strata, [(.28, (.072, .132, .048)), (.74, (.148, .218, .082))])
    color = g.mix(g.math('MULTIPLY', ledge, .72, True), color, moss)
    color = _ground_moss(g, color, height=.85, strength=.62)
    return _ink_grade(g, color, edge_r=.045, edge_amt=.55, ao_dist=.55, ao_amt=.52, top_lift=.03, bot_shade=.22)


def ink_wicker(name):
    g = Graph(name)
    wx = g.noise(g.place((22., 3.5, 18.)), 1., 3., .5)
    wy = g.noise(g.place((3.5, 22., 18.)), 1., 3., .5)
    fac = g.math('ADD', g.math('MULTIPLY', wx, .5), g.math('MULTIPLY', wy, .5), True)
    color = g.ramp(fac, [(.30, (.155, .095, .042)), (.52, (.340, .225, .105)), (.74, (.495, .360, .185))])
    return _ink_grade(g, color, edge_r=.012, edge_amt=.38, ao_dist=.12, ao_amt=.58, top_lift=.06)


def ink_water(name):
    g = Graph(name)
    pos = g.node('TexCoord').outputs['Object']
    sep = g.node('SeparateXYZ', {'Vector': pos})
    r2 = g.math('ADD', g.math('MULTIPLY', sep.outputs['X'], sep.outputs['X']),
                g.math('MULTIPLY', sep.outputs['Y'], sep.outputs['Y']))
    r = g.math('SQRT', r2)
    rip = g.math('SINE', g.math('MULTIPLY', r, 16.))
    wash = g.noise(g.place((3., 3., 3.)), 1., 3., .5)
    fac = g.math('ADD', g.math('MULTIPLY', rip, .22), g.math('MULTIPLY', wash, .78), True)
    color = g.ramp(fac, [(.22, (.024, .078, .088)), (.52, (.052, .148, .150)), (.78, (.115, .255, .240))])
    return _ink_grade(g, color, edge_r=.01, edge_amt=.25, ao_dist=.30, ao_amt=.65, top_lift=.04, bot_shade=0.)


def ink_pigment(name, dark, mid, light, edge_amt=.35, ao_amt=.45):
    g = Graph(name)
    wash = g.noise(g.place((4.0, 4.0, 4.0)), 1., 3., .5)
    color = g.ramp(wash, [(.25, dark), (.52, mid), (.78, light)])
    return _ink_grade(g, color, edge_r=.012, edge_amt=edge_amt, ao_dist=.12, ao_amt=ao_amt, top_lift=.08)


def ink_library():
    return {
        'ink_wood': ink_wood('ink_wood'),
        'ink_wood_x': ink_wood('ink_wood_x', axis=0),
        'ink_wood_dark': ink_wood('ink_wood_dark', (.032, .022, .020), (.072, .048, .042), (.125, .085, .072), axis=2),
        'ink_wood_light': ink_wood('ink_wood_light', (.21, .13, .062), (.38, .255, .130), (.52, .380, .210), axis=0),
        'ink_stone': ink_stone('ink_stone'),
        'ink_stone_dark': ink_stone('ink_stone_dark', (.225, .222, .192), (.355, .348, .302), (.460, .448, .392), moss_h=.45),
        'ink_bridge_stone': ink_stone('ink_bridge_stone', (.140, .136, .114), (.248, .240, .202), (.345, .332, .282), moss_h=.35),
        'ink_temple_stone': ink_stone('ink_temple_stone', (.085, .105, .092), (.165, .192, .168), (.265, .295, .255), moss_h=.65),
        'ink_obsidian': ink_stone('ink_obsidian', (.028, .026, .062), (.062, .058, .128), (.125, .120, .235), moss_h=0.),
        'ink_slate_dark': ink_stone('ink_slate_dark', (.095, .092, .108), (.175, .170, .195), (.265, .258, .288), moss_h=.35),
        'ink_tile': ink_tile('ink_tile'),
        'ink_tile_demonic': ink_tile('ink_tile_demonic', (.032, .020, .036), (.072, .045, .082), (.135, .092, .148)),
        'ink_tile_trim': ink_stone('ink_tile_trim', (.20, .185, .145), (.35, .325, .255), (.47, .435, .345), moss_h=0.),
        'ink_cloth': ink_cloth('ink_cloth', (.48, .41, .26), (.72, .63, .43), (.85, .78, .58)),
        'ink_cloth_cream': ink_cloth('ink_cloth_cream', (.48, .41, .26), (.72, .63, .43), (.85, .78, .58)),
        'ink_cloth_cinnabar': ink_cloth('ink_cloth_cinnabar', (.145, .022, .014), (.345, .054, .032), (.475, .088, .052)),
        'ink_cloth_wine': ink_cloth('ink_cloth_wine', (.068, .014, .026), (.165, .032, .056), (.255, .055, .088)),
        'ink_cloth_indigo': ink_cloth('ink_cloth_indigo', (.032, .082, .125), (.068, .165, .235), (.125, .245, .325)),
        'ink_cloth_jade': ink_cloth('ink_cloth_jade', (.028, .105, .082), (.065, .205, .160), (.125, .295, .235)),
        'ink_bark': ink_bark('ink_bark'),
        'ink_bark_elder': ink_bark('ink_bark_elder', (.115, .088, .066), (.245, .192, .142), (.375, .305, .228), moss_h=1.15),
        'ink_black_root': ink_bark('ink_black_root', (.022, .018, .024), (.062, .050, .058), (.125, .105, .112), moss_h=0.),
        'ink_bone': ink_pigment('ink_bone', (.34, .30, .22), (.60, .55, .43), (.78, .74, .62)),
        'ink_silk': ink_pigment('ink_silk', (.46, .47, .47), (.68, .69, .68), (.84, .85, .84), edge_amt=.2, ao_amt=.4),
        'ink_fur_brown': ink_pigment('ink_fur_brown', (.13, .08, .045), (.27, .175, .10), (.42, .29, .18)),
        'ink_fur_white': ink_pigment('ink_fur_white', (.46, .45, .42), (.70, .69, .65), (.86, .85, .81), edge_amt=.22, ao_amt=.4),
        'ink_fur_dark': ink_pigment('ink_fur_dark', (.03, .032, .042), (.075, .08, .10), (.15, .16, .19)),
        'ink_bamboo': ink_bamboo('ink_bamboo'),
        'ink_cliff': ink_cliff('ink_cliff'),
        'ink_leaf': ink_pigment('ink_leaf', (.065, .135, .048), (.145, .255, .088), (.245, .365, .140)),
        'ink_wicker': ink_wicker('ink_wicker'),
        'ink_rope': ink_pigment('ink_rope', (.22, .165, .082), (.38, .295, .160), (.52, .42, .24)),
        'ink_water': ink_water('ink_water'),
        'ink_ceramic': ink_pigment('ink_ceramic', (.18, .095, .055), (.34, .195, .115), (.48, .30, .185)),
        'ink_celadon': ink_pigment('ink_celadon', (.16, .28, .25), (.32, .48, .42), (.48, .65, .58), edge_amt=.26, ao_amt=.35),
        'ink_bronze': ink_pigment('ink_bronze', (.065, .062, .048), (.145, .135, .095), (.255, .235, .155), edge_amt=.38, ao_amt=.48),
        'ink_herb_gold': ink_pigment('ink_herb_gold', (.24, .18, .05), (.46, .36, .11), (.64, .52, .20), edge_amt=.26, ao_amt=.40),
        'ink_herb_brown': ink_pigment('ink_herb_brown', (.12, .065, .035), (.26, .145, .078), (.39, .23, .13), edge_amt=.28, ao_amt=.42),
        'ink_paper_warm': ink_pigment('ink_paper_warm', (.65, .48, .22), (.85, .68, .36), (.95, .82, .52), edge_amt=.18, ao_amt=.22),
        'jade': ink_pigment('jade', (.08, .28, .22), (.18, .50, .38), (.34, .70, .55), edge_amt=.28, ao_amt=.35),
        'old_gold': ink_pigment('old_gold', (.24, .145, .042), (.46, .305, .098), (.66, .48, .185), edge_amt=.35, ao_amt=.45),
        'fruit_peach': ink_pigment('fruit_peach', (.52, .12, .09), (.74, .28, .19), (.86, .62, .38), edge_amt=.24, ao_amt=.38),
        'fruit_persimmon': ink_pigment('fruit_persimmon', (.38, .11, .02), (.64, .24, .045), (.78, .40, .095), edge_amt=.24, ao_amt=.38),
        'fruit_pear': ink_pigment('fruit_pear', (.19, .30, .085), (.38, .52, .165), (.58, .66, .265), edge_amt=.24, ao_amt=.38),
        'fruit_plum': ink_pigment('fruit_plum', (.07, .025, .085), (.165, .062, .195), (.28, .13, .31), edge_amt=.24, ao_amt=.38),
    }
