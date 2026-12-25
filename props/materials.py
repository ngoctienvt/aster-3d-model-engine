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
    return {
        'wood_x': wood('wood_x', 0), 'wood_y': wood('wood_y', 1),
        'wood_z': wood('wood_z', 2), 'leather': leather('leather', (.17, .062, .028)),
        'iron': metal('iron', (.20, .205, .22), (.62, .62, .64), (.17, .062, .024, .7), .36, .8),
        'steel': metal('steel', (.46, .47, .50), (.86, .87, .90), (.16, .09, .05, .25), .20, .12),
        'brass': metal('brass', (.74, .43, .13), (.98, .74, .36), (.10, .075, .035, .55), .22, .25),
        'void': void.finish((.003, .003, .003, 1), 0., .95, 0., 0., .001),
    }
