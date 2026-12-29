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
    mats.update(qinglu_library())
    mats.update(stylized_pbr_library())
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
    return _ink_grade(g, color, edge_r=.015, edge_amt=.46, ao_dist=.25 if name.startswith('ql_wood') else .18,
                      ao_amt=.74 if name.startswith('ql_wood') else .58, top_lift=.06)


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
    if name == 'ql_tile':
        grid = g.node('Attribute', attribute_name='tile_grid').outputs['Vector']
        axes = g.node('SeparateXYZ', {'Vector': grid}).outputs
        phase = g.math('FRACT', axes['X'])
        course = g.math('FRACT', axes['Y'])
        glaze = g.ramp(phase, [(0., light), (.08, _hex('#84938B')), (.20, dark),
                               (.30, dark), (.56, mid), (.78, light), (.88, dark), (1., light)])
        color = g.mix(.88, color, glaze)
        row = g.math('FLOOR', axes['Y'])
        wave = g.math('SINE', g.math('MULTIPLY', row, 2.4))
        tone = g.math('ADD', 1., g.math('MULTIPLY', wave, .16))
        color = g.node('HueSaturation', {'Color': color, 'Value': tone, 'Saturation': 1.12}).outputs[0]
        color = g.mix(g.math('MULTIPLY', g.math('LESS_THAN', course, .23), .30), color, (*light, 1.))
        color = g.mix(g.math('LESS_THAN', course, .14), color, (.008, .015, .016, 1.))
        crest = g.math('MULTIPLY', g.math('LESS_THAN', axes['Y'], .22), axes['Z'])
        color = g.mix(crest, color, (*_hex('#91B4A4'), 1.))
        return _ink_grade(g, color, top_lift=.005, edge_amt=.24, ao_amt=.35)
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


# ── Stylized Anime Semi-PBR (WuWa Mt. Firmament/Rinascita × Granblue Relink) ──

def _srgb_to_lin(c):
    return tuple(pow(v, 2.2) for v in c)


def _hex(code):
    """Convert '#RRGGBB' sRGB hex string to linear RGB tuple for Blender shaders."""
    h = code.lstrip('#')
    return _srgb_to_lin((int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0))


def _ql_veined_stone(name, base_hex, dark_hex, light_hex, vein_hex, vein_scale=4.2, vein_width=0.055, moss_h=0.22):
    """Thanh Luc mineral stone with sparse hand-painted gold/ore veins and ink crevices."""
    g = Graph(name)
    broad = g.noise(g.place((1.8, 1.8, 1.8)), 1., 4., .55)
    strata = g.noise(g.place((1.4, 1.4, 3.6)), 1., 4., .58)
    fac = g.math('ADD', g.math('MULTIPLY', broad, .60), g.math('MULTIPLY', strata, .40), True)
    color = g.ramp(fac, [(.26, _hex(dark_hex)), (.52, _hex(base_hex)), (.78, _hex(light_hex))])
    jade = name in ('ql_jade', 'ql_jade_gold')
    if jade:
        plane = g.noise(g.place((.44, .29, .68)), 1., 1., .34)
        color = g.ramp(plane, [(.19, _hex(dark_hex)), (.44, _hex(base_hex)), (.77, _hex(light_hex))])
    elif moss_h > 0:
        color = _ground_moss(g, color, height=moss_h, strength=.35)
    # Sparse crisp mineral vein band around noise value 0.5
    vn = g.noise(g.place((vein_scale, vein_scale, vein_scale * 1.3)), 1., 4., .60)
    dist = g.math('ABSOLUTE', g.math('SUBTRACT', vn, .50))
    if name == 'ql_moonstone':
        altitude = g.node('SeparateXYZ', {'Vector': g.node('NewGeometry').outputs['Position']}).outputs['Z']
        color = g.mix(g.ramp(altitude, [(0., (1,1,1)), (.31, (0,0,0))]), color, _hex('#33414b') + (1.,))
    if jade or name in ('ql_river_crag','ql_moonstone','ql_rust'):
        axes = g.node('SeparateXYZ', {'Vector': g.node('NewGeometry').outputs['Position']}).outputs
        slope = g.math('ADD', g.math('MULTIPLY', axes['X'], .76), g.math('MULTIPLY', axes['Y'], .46))
        band = g.math('ADD', slope, g.math('MULTIPLY', axes['Z'], .48))
        warped = g.math('ADD', band, g.math('MULTIPLY', strata, .21))
        dist = g.math('ABSOLUTE', g.math('SUBTRACT', warped, .37))
    if jade:
        seam = g.math('FRACT', g.math('MULTIPLY', warped, .81))
        dist = g.math('ABSOLUTE', g.math('SUBTRACT', seam, .41))
        vein_width = .008 if name == 'ql_jade' else .004
    if name == 'ql_rust':
        dist = g.math('MINIMUM', dist, g.math('ABSOLUTE', g.math('ADD', warped, .035)))
    vein_mask = g.ramp(dist, [(0.0, (1, 1, 1)), (vein_width, (.8, .8, .8)), (vein_width * 2.2, (0, 0, 0))])
    color = g.mix(vein_mask, color, _hex(vein_hex) + (1.,))
    return _ink_grade(g, color, edge_r=.018, edge_amt=.46, ao_dist=.18, ao_amt=.50, top_lift=.07,
                      ink_col=_hex('#263334') + (1.,))


def qinglu_library():
    """Thuy Mac Thanh Luc Diem Kim palette (Art Style Bible sRGB-calibrated ink-wash materials)."""
    ink = _hex('#263334') + (1.,)
    return {
        'ql_tile': ink_tile('ql_tile', _hex('#293332'), _hex('#4C605C'), _hex('#6B7E78')),
        'ql_tile_trim': ink_tile('ql_tile_trim', _hex('#293937'), _hex('#40605D'), _hex('#687D76')),
        'ql_bark': ink_wood('ql_bark', _hex('#322e33'), _hex('#74655e'), _hex('#ac9982'), axis=2),
        'ql_bark_ink': ink_wood('ql_bark_ink', _hex('#1c2430'), _hex('#524948'), _hex('#867469'), axis=2),
        'ql_moonstone': _ql_veined_stone('ql_moonstone', '#8e9e9d', '#384555', '#c6cfc1', '#dbe0cd', vein_scale=.72, vein_width=.003),
        'ql_ling': _ql_veined_stone('ql_ling', '#45c3bf', '#1b6398', '#98f4db', '#eaffed', vein_scale=2.6, vein_width=.022),
        'ql_rust': _ql_veined_stone('ql_rust', '#635952', '#353439', '#918679', '#F19656', vein_scale=1.1, vein_width=.012),
        'ql_wood': ink_wood('ql_wood', _hex('#6E4427'), _hex('#A26A43'), _hex('#C0865B'), axis=2),
        'ql_wood_x': ink_wood('ql_wood_x', _hex('#6E4427'), _hex('#A26A43'), _hex('#C0865B'), axis=0),
        'ql_wood_dark': ink_wood('ql_wood_dark', _hex('#3B2618'), _hex('#5E3D26'), _hex('#7C5235'), axis=2),
        'ql_wood_light': ink_wood('ql_wood_light', _hex('#8F613B'), _hex('#BA885A'), _hex('#D6AB7E'), axis=0),
        'ql_plaster': ink_cloth('ql_plaster', _hex('#D9CCB0'), _hex('#F5EDD6'), _hex('#FCF7E8')),
        'ql_stone': ink_stone('ql_stone', _hex('#9E8D68'), _hex('#C4B186'), _hex('#DDD0AA'), moss_h=.24),
        'ql_stone_dark': ink_stone('ql_stone_dark', _hex('#3C4A49'), _hex('#586B69'), _hex('#768A86'), moss_h=.26),
        'ql_kaki': ink_pigment('ql_kaki', _hex('#F3310B'), _hex('#FF7115'), _hex('#FFCA51'), edge_amt=.035, ao_amt=.01),
        'ql_grain': ink_pigment('ql_grain', _hex('#C68229'), _hex('#F3BD42'), _hex('#FFE599'), edge_amt=.16, ao_amt=.21),
        'ql_bud': ink_pigment('ql_bud', _hex('#D7312D'), _hex('#FF6454'), _hex('#FFBC86'), edge_amt=.12, ao_amt=.14),
        'ql_river_crag': _ql_veined_stone('ql_river_crag', '#639F92', '#244B54', '#C2D9A7', '#FFD37A', vein_scale=.72, vein_width=.004, moss_h=.29),
        'ql_jade': _ql_veined_stone('ql_jade', '#288477', '#285679', '#49A898', '#72ADA4', vein_scale=3.2, vein_width=0.03, moss_h=.22),
        'ql_jade_gold': _ql_veined_stone('ql_jade_gold', '#288477', '#285679', '#4EB09F', '#DCB568', vein_scale=4.5, vein_width=0.042, moss_h=.18),
        'ql_ore': _ql_veined_stone('ql_ore', '#444A4D', '#263334', '#636B6E', '#C47B46', vein_scale=4.8, vein_width=0.065, moss_h=.16),
        'ql_gold': ink_pigment('ql_gold', _hex('#9E7838'), _hex('#C9A35C'), _hex('#E5C47A'), edge_amt=.32, ao_amt=.42),
        'ql_water': ink_water('ql_water'),
        'ql_orchid': ink_pigment('ql_orchid', _hex('#502D68'), _hex('#9955B6'), _hex('#DAA4E6')),
        'ql_iris': ink_pigment('ql_iris', _hex('#193D78'), _hex('#376CD0'), _hex('#93BAF0')),
        'ql_mist': ink_pigment('ql_mist', _hex('#749896'), _hex('#B4D1C9'), _hex('#ECF1DF'), edge_amt=.08, ao_amt=.10),
        'ql_glint': ink_pigment('ql_glint', _hex('#68CABC'), _hex('#ACF5DB'), _hex('#F4FFEC'), edge_amt=.08, ao_amt=.08),
        'ql_pine': ink_pigment('ql_pine', _hex('#285679'), _hex('#288477'), _hex('#559E84'), edge_amt=.34, ao_amt=.48),
        'ql_bamboo': ink_pigment('ql_bamboo', _hex('#4E6E3C'), _hex('#78965C'), _hex('#9AB57C'), edge_amt=.30, ao_amt=.44),
        'ql_grass': ink_pigment('ql_grass', _hex('#78965C'), _hex('#9AB57C'), _hex('#B2C989'), edge_amt=.24, ao_amt=.10),
        'ql_wheat': ink_pigment('ql_wheat', _hex('#A6833A'), _hex('#D4AF5A'), _hex('#EAD084'), edge_amt=.26, ao_amt=.40),
        'ql_soil': ink_pigment('ql_soil', _hex('#5C4B33'), _hex('#856F4D'), _hex('#A8916A'), edge_amt=.24, ao_amt=.46),
        'ql_iron': ink_pigment('ql_iron', _hex('#263334'), _hex('#3E4A4D'), _hex('#5C6B6E'), edge_amt=.38, ao_amt=.48),
        'ql_cinnabar': ink_pigment('ql_cinnabar', _hex('#822E24'), _hex('#B94A3D'), _hex('#D96B5B'), edge_amt=.28, ao_amt=.40),
        'ql_sack': ink_cloth('ql_sack', _hex('#B09A72'), _hex('#D4BD8B'), _hex('#E8D7AE')),
        'ql_quilt': ink_cloth('ql_quilt', _hex('#2F5E55'), _hex('#478075'), _hex('#6BA196')),
    }


def _painterly_brush(g, scale=2.2, stretch=(1.0, 2.8, 1.4)):
    """Directional hand-painted brushstroke & stylized gouache wash breakup (eliminates raw uniform noise)."""
    vec = g.place((scale * stretch[0], scale * stretch[1], scale * stretch[2]))
    stroke = g.noise(vec, 1., 4., .52)
    cell = g.node('TexVoronoi', {'Vector': g.place((scale * 1.4, scale * 2.1, scale * 1.5)), 'Scale': 1.0}, feature='F1').outputs['Distance']
    # Softly quantize gouache wash into clean painterly steps without harsh banding
    blend = g.math('ADD', g.math('MULTIPLY', stroke, .68), g.math('MULTIPLY', cell, .32), True)
    return g.ramp(blend, [(.18, (.08, .08, .08)), (.45, (.46, .46, .46)), (.66, (.68, .68, .68)), (.88, (.96, .96, .96))])


def _top_coat(g, color, rough, height, dark_srgb, mid_srgb, light_srgb,
              coat_rough=.86, threshold=.56, strength=.86, scale=1.4):
    """Generic upward-facing biome coat (snow, moss, volcanic ash, desert sand) on ledges (normal.z > threshold)."""
    nz = g.node('SeparateXYZ', {'Vector': g.node('NewGeometry').outputs['Normal']}).outputs['Z']
    drift = g.noise(g.place((scale, scale, scale)), 1., 4., .52)
    fine = g.noise(g.place((scale * 5.0, scale * 5.0, scale * 5.0)), 1., 3., .45)
    nz_noisy = g.math('ADD', nz, g.math('MULTIPLY', g.math('SUBTRACT', drift, .5), .34))
    mask = g.ramp(nz_noisy, [(max(0.0, threshold - .10), (0, 0, 0)), (min(1.0, threshold + .14), (1, 1, 1))])
    mask = g.math('MULTIPLY', mask, strength, True)
    coat_col = g.ramp(g.math('ADD', g.math('MULTIPLY', drift, .72), g.math('MULTIPLY', fine, .28), True), [
        (.25, _srgb_to_lin(dark_srgb)),
        (.55, _srgb_to_lin(mid_srgb)),
        (.82, _srgb_to_lin(light_srgb)),
    ])
    out_col = g.mix(mask, color, coat_col)
    out_rough = g.math('ADD', g.math('MULTIPLY', rough, g.math('SUBTRACT', 1., mask)), g.math('MULTIPLY', mask, coat_rough), True)
    out_h = g.math('ADD', g.math('MULTIPLY', height, g.math('SUBTRACT', 1., g.math('MULTIPLY', mask, .7))),
                   g.math('MULTIPLY', fine, g.math('MULTIPLY', mask, .35)))
    return out_col, out_rough, out_h


def _top_snow(g, color, rough, height, threshold=.56, strength=.86, scale=1.4):
    """Blend clean stylized snow onto upward-facing ledges (normal.z > threshold)."""
    return _top_coat(g, color, rough, height, (.66, .74, .84), (.76, .83, .91), (.82, .88, .94),
                     coat_rough=.86, threshold=threshold, strength=strength, scale=scale)


def _semi_pbr_grade(g, color, metallic, rough, height, bump_str=.38, bump_dist=.004,
                    edge_r=.018, edge_lift=.14, ao_dist=.28, ao_amt=.36,
                    crevice_col=(.010, .016, .042, 1.), edge_col=(.65, .76, .92, 1.)):
    """Stylized Semi-PBR pass: clean edge highlights + deep colored crevice AO, preserving full PBR maps."""
    out = color
    if edge_lift > 0:
        edge = g.ramp(g.edges(edge_r), [(.22, (0, 0, 0)), (.68, (1, 1, 1))])
        out = g.mix(g.math('MULTIPLY', edge, edge_lift, True), out, edge_col)
    if ao_amt > 0:
        dirt = g.dirt(ao_dist)
        out = g.mix(g.math('MULTIPLY', dirt, ao_amt, True), out, crevice_col)
    return g.finish(out, metallic, rough, height, bump_str, bump_dist)


def pbr_ice_granite(name, dark_srgb=(.17, .22, .32), mid_srgb=(.25, .32, .44), light_srgb=(.34, .42, .54),
                    snow_thresh=.56, snow_str=.84):
    g = Graph(name)
    strata = g.noise(g.place((1.1, 1.1, 3.6)), 1., 5., .58)
    brush = _painterly_brush(g, scale=1.6, stretch=(1.0, 2.6, 1.2))
    grain = g.noise(g.place((8.0, 8.0, 8.0)), 1., 3., .45)
    fac = g.math('ADD', g.math('MULTIPLY', strata, .54), g.math('MULTIPLY', brush, .46), True)
    color = g.ramp(fac, [
        (.22, _srgb_to_lin(dark_srgb)),
        (.52, _srgb_to_lin(mid_srgb)),
        (.82, _srgb_to_lin(light_srgb)),
    ])
    tint = g.math('ADD', g.math('MULTIPLY', g.piece(), .16), .92)
    color = g.node('HueSaturation', {'Color': color, 'Value': tint, 'Saturation': .98}).outputs[0]
    rough = g.math('ADD', .60, g.math('MULTIPLY', fac, .24), True)
    height = g.math('ADD', g.math('MULTIPLY', strata, .64), g.math('MULTIPLY', grain, .36))
    if snow_str > 0:
        color, rough, height = _top_snow(g, color, rough, height, threshold=snow_thresh, strength=snow_str)
    return _semi_pbr_grade(g, color, 0., rough, height, bump_str=.52, bump_dist=.006, edge_r=.026, edge_lift=.22, ao_dist=.42, ao_amt=.46)


def pbr_ice_glacier(name, dark_srgb=(.11, .30, .45), mid_srgb=(.20, .48, .68), light_srgb=(.38, .70, .86),
                    rough_lo=.12, rough_hi=.28, snow_str=.42):
    g = Graph(name)
    facet = g.node('TexVoronoi', {'Vector': g.place((1.8, 1.8, 1.1)), 'Scale': 1.0}, feature='F1').outputs['Distance']
    vein = g.noise(g.place((3.2, 3.2, 1.6)), 1., 5., .55)
    brush = _painterly_brush(g, scale=1.9, stretch=(1.2, 1.2, 2.8))
    fac = g.math('ADD', g.math('MULTIPLY', facet, .48), g.math('ADD', g.math('MULTIPLY', vein, .32), g.math('MULTIPLY', brush, .20), True), True)
    color = g.ramp(fac, [
        (.20, _srgb_to_lin(dark_srgb)),
        (.52, _srgb_to_lin(mid_srgb)),
        (.84, _srgb_to_lin(light_srgb)),
    ])
    rough = g.math('ADD', rough_lo, g.math('MULTIPLY', vein, rough_hi - rough_lo), True)
    height = g.math('ADD', g.math('MULTIPLY', facet, .60), g.math('MULTIPLY', vein, .40))
    if snow_str > 0:
        color, rough, height = _top_snow(g, color, rough, height, threshold=.68, strength=snow_str, scale=1.8)
    return _semi_pbr_grade(g, color, 0., rough, height, bump_str=.38, bump_dist=.0045, edge_r=.022, edge_lift=.28,
                           ao_dist=.30, ao_amt=.32, crevice_col=(.014, .055, .135, 1.), edge_col=(.76, .94, 1.0, 1.))


def pbr_ice_snow(name):
    g = Graph(name)
    drift = g.noise(g.place((1.3, 2.6, 1.3)), 1., 4., .52)
    fine = g.noise(g.place((9.0, 9.0, 9.0)), 1., 3., .45)
    fac = g.math('ADD', g.math('MULTIPLY', drift, .74), g.math('MULTIPLY', fine, .26), True)
    color = g.ramp(fac, [
        (.22, _srgb_to_lin((.62, .71, .83))),
        (.54, _srgb_to_lin((.74, .81, .90))),
        (.84, _srgb_to_lin((.82, .87, .94))),
    ])
    rough = g.math('ADD', .78, g.math('MULTIPLY', fine, .14), True)
    return _semi_pbr_grade(g, color, 0., rough, fac, bump_str=.26, bump_dist=.0035, edge_r=.018, edge_lift=.08,
                           ao_dist=.34, ao_amt=.32, crevice_col=(.085, .155, .310, 1.))


def pbr_ice_metal(name, base_srgb, shine_srgb, metallic_val=.85, rough_lo=.24, rough_hi=.44, frost_str=.25):
    g = Graph(name)
    cloud = g.noise(g.place((4.5, 4.5, 4.5)), 1., 4., .55)
    fine = g.noise(g.place((24., 24., 24.)), 1., 3., .45)
    base = _srgb_to_lin(base_srgb)
    shine = _srgb_to_lin(shine_srgb)
    color = g.mix(cloud, tuple(c * .70 for c in base) + (1,), base + (1,))
    rough = g.math('ADD', rough_lo, g.math('MULTIPLY', cloud, rough_hi - rough_lo), True)
    height = g.math('ADD', g.math('MULTIPLY', cloud, .65), g.math('MULTIPLY', fine, .35))
    metallic = g.math('ADD', metallic_val, 0., True)
    if frost_str > 0:
        color, rough, height = _top_snow(g, color, rough, height, threshold=.68, strength=frost_str, scale=2.5)
    return _semi_pbr_grade(g, color, metallic, rough, height, bump_str=.34, bump_dist=.0025, edge_r=.012, edge_lift=.28,
                           ao_dist=.20, ao_amt=.38, edge_col=(*shine, 1.))


def pbr_ice_pine_bark(name):
    g = Graph(name)
    furrow = g.noise(g.place((7.5, 7.5, 1.0)), 1., 5., .60)
    brush = _painterly_brush(g, scale=2.2, stretch=(3.2, 3.2, 0.8))
    fac = g.math('ADD', g.math('MULTIPLY', furrow, .66), g.math('MULTIPLY', brush, .34), True)
    color = g.ramp(fac, [
        (.26, _srgb_to_lin((.12, .11, .15))),
        (.52, _srgb_to_lin((.20, .18, .23))),
        (.78, _srgb_to_lin((.29, .26, .32))),
    ])
    rough = g.math('ADD', .82, g.math('MULTIPLY', furrow, .12), True)
    color, rough, height = _top_snow(g, color, rough, fac, threshold=.54, strength=.84, scale=2.0)
    return _semi_pbr_grade(g, color, 0., rough, height, bump_str=.52, bump_dist=.0045, edge_r=.024, edge_lift=.12, ao_dist=.34, ao_amt=.44)


def pbr_ice_pine_foliage(name):
    """Stylized frosted alpine spruce/pine boughs: deep blue-pine evergreen underside + sculpted snow drifts on top."""
    g = Graph(name)
    needles = g.noise(g.place((9.5, 9.5, 5.5)), 1., 4., .62)
    brush = _painterly_brush(g, scale=2.6, stretch=(2.2, 2.2, 1.4))
    fac = g.math('ADD', g.math('MULTIPLY', needles, .62), g.math('MULTIPLY', brush, .38), True)
    color = g.ramp(fac, [
        (.24, _srgb_to_lin((.06, .13, .19))),
        (.52, _srgb_to_lin((.11, .22, .29))),
        (.80, _srgb_to_lin((.19, .33, .40))),
    ])
    rough = g.math('ADD', .74, g.math('MULTIPLY', needles, .18), True)
    color, rough, height = _top_snow(g, color, rough, fac, threshold=.36, strength=.92, scale=2.2)
    return _semi_pbr_grade(g, color, 0., rough, height, bump_str=.46, bump_dist=.004, edge_r=.020, edge_lift=.14, ao_dist=.32, ao_amt=.46)


def pbr_biome_library(biome='ice'):
    """Generic Stylized Anime Semi-PBR biome library ('ice', 'forest', 'volcanic', 'desert')."""
    if biome == 'ice':
        return stylized_pbr_library()
    presets = {
        'forest':   ((.16, .18, .17), (.26, .28, .25), (.38, .40, .35), (.09, .18, .08), (.16, .30, .12), (.26, .42, .18), (.02, .05, .02, 1.)),
        'volcanic': ((.11, .10, .12), (.19, .17, .20), (.29, .26, .28), (.16, .14, .15), (.24, .21, .22), (.34, .30, .30), (.05, .01, .01, 1.)),
        'desert':   ((.34, .24, .16), (.52, .38, .25), (.68, .54, .37), (.58, .46, .30), (.72, .59, .41), (.84, .72, .54), (.08, .04, .02, 1.)),
    }
    d, m, l, cd, cm, cl, cr = presets.get(biome, presets['forest'])
    def stone_fn(nm, coat_str=.80):
        g = Graph(nm)
        strata = g.noise(g.place((1.2, 1.2, 3.2)), 1., 5., .56)
        brush = _painterly_brush(g, scale=1.7)
        fac = g.math('ADD', g.math('MULTIPLY', strata, .55), g.math('MULTIPLY', brush, .45), True)
        col = g.ramp(fac, [(.22, _srgb_to_lin(d)), (.52, _srgb_to_lin(m)), (.82, _srgb_to_lin(l))])
        rough = g.math('ADD', .64, g.math('MULTIPLY', fac, .22), True)
        col, rough, h = _top_coat(g, col, rough, strata, cd, cm, cl, threshold=.56, strength=coat_str)
        return _semi_pbr_grade(g, col, 0., rough, h, bump_str=.50, bump_dist=.0055, edge_r=.024, edge_lift=.18, ao_dist=.38, ao_amt=.44, crevice_col=cr)
    return {
        f'{biome}_stone': stone_fn(f'{biome}_stone', .82),
        f'{biome}_stone_dark': stone_fn(f'{biome}_stone_dark', .45),
        f'{biome}_brass': pbr_ice_metal(f'{biome}_brass', (.62, .47, .22), (.86, .70, .40), metallic_val=.86, frost_str=0.),
    }


def stylized_pbr_library():
    return {
        'ice_granite': pbr_ice_granite('ice_granite'),
        'ice_granite_dark': pbr_ice_granite('ice_granite_dark', (.11, .15, .23), (.17, .23, .33), (.25, .32, .43), snow_thresh=.62, snow_str=.65),
        'ice_glacier': pbr_ice_glacier('ice_glacier'),
        'ice_crystal': pbr_ice_glacier('ice_crystal', (.14, .41, .60), (.28, .62, .80), (.52, .82, .94), rough_lo=.08, rough_hi=.20, snow_str=0.),
        'ice_snow': pbr_ice_snow('ice_snow'),
        'ice_brass': pbr_ice_metal('ice_brass', (.63, .48, .24), (.88, .73, .44), metallic_val=.88, rough_lo=.22, rough_hi=.40, frost_str=.20),
        'ice_iron_frost': pbr_ice_metal('ice_iron_frost', (.14, .17, .22), (.36, .42, .52), metallic_val=.78, rough_lo=.36, rough_hi=.54, frost_str=.30),
        'ice_pine_bark': pbr_ice_pine_bark('ice_pine_bark'),
        'ice_pine_foliage': pbr_ice_pine_foliage('ice_pine_foliage'),
    }
