"""Reusable prop pieces. Every call builds either the detailed source or its light game mesh.

Units are metres, Z up, front faces -Y (becomes +Z in Godot). Vertices are written in
world space so the procedural materials share one coordinate system.
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector, noise


class Kit:
    def __init__(self, detailed):
        self.hi = detailed
        self.parts = {}
        self.part = None

    def begin(self, part, pivot=(0, 0, 0)):
        self.part = part
        self.parts[part] = dict(objects=[], pivot=Vector(pivot))

    def _finish(self, bm, mat, wobble=0.0):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if self.hi and wobble:
            seed = Vector((len(self.parts[self.part]['objects']) * 3.7, 0, 0))
            for v in bm.verts:
                v.co += noise.noise_vector(v.co * 9 + seed) * wobble
        mesh = bpy.data.meshes.new(f'{self.part}_{mat}')
        bm.to_mesh(mesh)
        bm.free()
        mesh.shade_smooth()
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj['mat'] = mat
        if self.hi:
            # Survives joining, unlike a per-object random value.
            count = len(self.parts[self.part]['objects'])
            tag = mesh.attributes.new('piece', 'FLOAT', 'FACE')
            tag.data.foreach_set('value', [(count * .618034 + .137) % 1] * len(mesh.polygons))
        bpy.context.scene.collection.objects.link(obj)
        self.parts[self.part]['objects'].append(obj)
        return obj

    def _soften(self, bm, width):
        # Rounding is baked. Chamfers on the light mesh only add slivers to the UV map.
        if not width or not self.hi:
            return
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7]
        bmesh.ops.bevel(bm, geom=sharp, offset=width, segments=3,
                        profile=.5, affect='EDGES', clamp_overlap=True)

    def _slice(self, bm, axis, step=.02):
        """Extra loops so the detailed outline can wander slightly."""
        co = [v.co[axis] for v in bm.verts]
        n = Vector((0, 0, 0))
        n[axis] = 1
        at = min(co) + step
        while at < max(co) - step / 2:
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=n * at, plane_no=n)
            at += step

    def slab(self, center, size, mat, bevel=.003, wobble=0.0, turn=None, detail_only=False):
        if detail_only and not self.hi:
            return None
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
        self._soften(bm, bevel)
        if self.hi and wobble:
            self._slice(bm, max(range(3), key=lambda i: size[i]))
        rot = turn or Matrix.Identity(4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot, verts=bm.verts)
        return self._finish(bm, mat, wobble)

    def arch(self, x0, x1, radii, thick, base, mat, a0=0., a1=math.pi, bevel=.003, wobble=0.0, segs=14):
        """Curved strip following an ellipse from front (0) over the top to back (pi)."""
        n = max(4, round((90 if self.hi else segs) * (a1 - a0) / math.pi))
        bm = bmesh.new()
        rings = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            c, s = -math.cos(a), math.sin(a)
            o = (radii[0] * c, base + radii[1] * s)
            q = ((radii[0] - thick) * c, base + (radii[1] - thick) * s)
            rings.append([bm.verts.new((x, *p)) for x, p in ((x0, o), (x1, o), (x1, q), (x0, q))])
        for r, t in zip(rings, rings[1:]):
            for k in range(4):
                bm.faces.new((r[k], r[(k + 1) % 4], t[(k + 1) % 4], t[k]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        self._soften(bm, bevel)
        if self.hi and wobble:
            self._slice(bm, 0)
        return self._finish(bm, mat, wobble)

    def dome_end(self, x0, x1, radii, base, mat, bevel=.003, z0=None, z1=None, wobble=0.0):
        """Half-ellipse panel, optionally one horizontal plank cut from it."""
        bm = bmesh.new()
        n = 72 if self.hi else 14
        side = []
        for x in (x0, x1):
            side.append([bm.verts.new((x, -radii[0] * math.cos(math.pi * i / n),
                                       base + radii[1] * math.sin(math.pi * i / n))) for i in range(n + 1)])
        bm.faces.new(side[0])
        bm.faces.new(side[1][::-1])
        for i in range(n + 1):
            j = (i + 1) % (n + 1)
            bm.faces.new((side[0][i], side[1][i], side[1][j], side[0][j]))
        for z, up in ((z0, -1), (z1, 1)):
            if z is not None:
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, up),
                                             clear_outer=True)['geom_cut']
                bmesh.ops.contextual_create(bm, geom=[e for e in cut if isinstance(e, bmesh.types.BMEdge)])
        self._soften(bm, bevel)
        return self._finish(bm, mat, wobble)

    def sheet(self, outline, half, mat, fine, coarse):
        """Closed curved plate in the XZ plane, for blades, spikes and shields.

        outline(u, v) gives (x, z) and half(u, v) half the thickness, both for 0..1.
        """
        nu, nv = fine if self.hi else coarse
        bm = bmesh.new()
        sides = []
        for s in (-1, 1):
            grid = []
            for i in range(nu + 1):
                row = []
                for j in range(nv + 1):
                    u, v = i / nu, j / nv
                    x, z = outline(u, v)
                    row.append(bm.verts.new((x, s * half(u, v), z)))
                grid.append(row)
            sides.append(grid)
            for a, b in zip(grid, grid[1:]):
                for j in range(nv):
                    bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        a, b = sides
        loop = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)]
        loop += [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
        for (i, j), (m, n) in zip(loop, loop[1:] + loop[:1]):
            bm.faces.new((a[i][j], a[m][n], b[m][n], b[i][j]))
        return self._finish(bm, mat)

    def tray(self, size, z0, wall, mat):
        """Light mesh only: hollow open box as one closed surface."""
        bm = bmesh.new()
        w, d, h = size
        def loop(x, y, z):
            return [bm.verts.new(p) for p in ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]
        a, b = loop(w / 2, d / 2, z0), loop(w / 2, d / 2, z0 + h)
        c, e = loop(w / 2 - wall, d / 2 - wall, z0 + h), loop(w / 2 - wall, d / 2 - wall, z0 + wall)
        for r, t in ((a, b), (b, c), (c, e)):
            for k in range(4):
                bm.faces.new((r[k], r[(k + 1) % 4], t[(k + 1) % 4], t[k]))
        bm.faces.new(a[::-1])
        bm.faces.new(e)
        return self._finish(bm, mat)

    def hood(self, half_width, radii, base, wall, mat, segs=14):
        """Light mesh only: hollow barrel lid as one closed surface."""
        bm = bmesh.new()
        def shell(hw, ry, rz):
            return [[bm.verts.new((x, -ry * math.cos(math.pi * i / segs), base + rz * math.sin(math.pi * i / segs)))
                     for i in range(segs + 1)] for x in (-hw, hw)]
        out = shell(half_width, *radii)
        inn = shell(half_width - wall, radii[0] - wall, radii[1] - wall)
        for s in (out, inn):
            for i in range(segs):
                bm.faces.new((s[0][i], s[1][i], s[1][i + 1], s[0][i + 1]))
            bm.faces.new(s[0])
            bm.faces.new(s[1])
        rim = [(0, 0), (1, 0), (1, segs), (0, segs)]
        for (s, i), (t, j) in zip(rim, rim[1:] + rim[:1]):
            bm.faces.new((out[s][i], out[t][j], inn[t][j], inn[s][i]))
        return self._finish(bm, mat)

    def rivet(self, at, normal, mat, r=.0085):
        """Baked detail: exists only in the source mesh."""
        if not self.hi:
            return
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        turn = Vector(normal).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        flat = Matrix.Diagonal((1, 1, .62, 1))
        bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ turn @ flat, verts=bm.verts)
        self._finish(bm, mat)

    def rod(self, center, axis, r, length, mat, bevel=.002):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40 if self.hi else 10, radius1=r, radius2=r, depth=length)
        self._soften(bm, bevel if self.hi else 0)
        turn = Vector(axis).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ turn, verts=bm.verts)
        return self._finish(bm, mat)

    def bail(self, center, major, minor, mat, a0=math.pi, a1=2 * math.pi):
        """Hanging handle: an arc of a torus in the YZ plane, capped at both ends."""
        n, m = (64, 24) if self.hi else (10, 6)
        bm = bmesh.new()
        rings = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            out = Vector((0, math.cos(a), math.sin(a)))
            mid = Vector(center) + out * major
            rings.append([bm.verts.new(mid + (out * math.cos(b) + Vector((1, 0, 0)) * math.sin(b)) * minor)
                          for b in (2 * math.pi * k / m for k in range(m))])
        for r, t in zip(rings, rings[1:]):
            for k in range(m):
                bm.faces.new((r[k], r[(k + 1) % m], t[(k + 1) % m], t[k]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        return self._finish(bm, mat)
