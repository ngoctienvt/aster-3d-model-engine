"""Reusable prop pieces. Every call builds either the detailed source or its light game mesh.

Units are metres, Z up, front faces -Y (becomes +Z in Godot). Vertices are written in
world space so the procedural materials share one coordinate system.
"""
import math
import random
import bmesh
import bpy
from mathutils import Matrix, Vector, noise


class Kit:
    def static(self, points, faces, material):
        mesh = bmesh.new()
        vertices = [mesh.verts.new(tuple(point)) for point in points]
        for face in faces:
            mesh.faces.new([vertices[index] for index in face])
        if any(not edge.is_manifold for edge in mesh.edges):
            mesh.free()
            raise ValueError(f'Non-manifold static mesh: {self.part}')
        return self._finish(mesh, material)

    def relief_loft(self, rings, material, sides=16, flutes=0, depth=0.0):
        points, faces = [], []
        for level, (height, lateral, forward, width, radius) in enumerate(rings):
            for step in range(sides):
                angle = math.tau * step / sides
                ripple = 1 + depth * math.cos(flutes * angle + level * .18)
                points.append((lateral + width * ripple * math.cos(angle),
                               forward + radius * ripple * math.sin(angle), height))
                if level:
                    start = (level - 1) * sides + step
                    end = (level - 1) * sides + (step + 1) % sides
                    faces.append((start, end, end + sides, start + sides))
        faces.extend([tuple(reversed(range(sides))), tuple(range(len(points) - sides, len(points)))])
        return self.static(points, faces, material)

    def __init__(self, detailed):
        self.hi = detailed
        self.parts = {}
        self.part = None

    def begin(self, part, pivot=(0, 0, 0), direct_tex=None, alpha=False, mat_name=None, cull=True, solid_mat=None):
        self.part = part
        self.parts[part] = dict(objects=[], pivot=Vector(pivot), direct_tex=direct_tex,
                                alpha=alpha, mat_name=mat_name, cull=cull, solid_mat=solid_mat)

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

    def lathe(self, profile, mat, segs_hi=48, segs_lo=16, center=(0, 0, 0),
              wobble=0.0, cap_bot=True, cap_top=True, closed=False, bevel=0.0, turn=None):
        """Solid of revolution around Z. profile is a list of (radius, z) pairs."""
        n = segs_hi if self.hi else segs_lo
        bm = bmesh.new()
        rings = []
        for r, z in profile:
            if r <= 1e-5:
                rings.append([bm.verts.new((0.0, 0.0, z))])
            else:
                rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / n),
                                            r * math.sin(2 * math.pi * k / n), z)) for k in range(n)])
        pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
        for a, b in pairs:
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                for k in range(n):
                    bm.faces.new((a[0], b[(k + 1) % n], b[k]))
            elif len(b) == 1:
                for k in range(n):
                    bm.faces.new((a[k], a[(k + 1) % n], b[0]))
            else:
                for k in range(n):
                    bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if not closed and cap_bot and len(rings[0]) > 2:
            bm.faces.new(rings[0][::-1])
        if not closed and cap_top and len(rings[-1]) > 2:
            bm.faces.new(rings[-1])
        self._soften(bm, bevel)
        rot = turn or Matrix.Identity(4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot, verts=bm.verts)
        return self._finish(bm, mat, wobble)

    def tube(self, points, radii, mat, segs_hi=24, segs_lo=8, cap_start=True,
             cap_end=True, wobble=0.0, flute=None, subdiv_hi=3):
        """Tapered tube swept along a 3D curve using parallel-transport frames."""
        pts = [Vector(p) for p in points]
        rads = [radii] * len(pts) if isinstance(radii, (int, float)) else list(radii)
        if self.hi and subdiv_hi > 1 and len(pts) >= 3:
            s_pts, s_rads = [], []
            m = len(pts)
            for i in range(m - 1):
                p0 = pts[max(0, i - 1)]
                p1, p2 = pts[i], pts[i + 1]
                p3 = pts[min(m - 1, i + 2)]
                r1, r2 = rads[i], rads[i + 1]
                steps = subdiv_hi if i < m - 2 else subdiv_hi + 1
                for s in range(steps):
                    t = s / subdiv_hi
                    t2, t3 = t * t, t * t * t
                    p = 0.5 * ((2 * p1) + (-p0 + p2) * t
                               + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
                    s_pts.append(p)
                    s_rads.append(r1 + (r2 - r1) * t)
            pts, rads = s_pts, s_rads
        n = segs_hi if self.hi else segs_lo
        bm = bmesh.new()
        tangents = []
        for i in range(len(pts)):
            if i == 0:
                t = pts[1] - pts[0]
            elif i == len(pts) - 1:
                t = pts[-1] - pts[-2]
            else:
                t = pts[i + 1] - pts[i - 1]
            tangents.append(t.normalized() if t.length > 1e-6 else Vector((0, 0, 1)))
        ref = Vector((1, 0, 0)) if abs(tangents[0].x) < 0.85 else Vector((0, 1, 0))
        normal = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
        rings = []
        total = max(1, len(pts) - 1)
        for i, (p, r, t) in enumerate(zip(pts, rads, tangents)):
            if i > 0:
                rot = tangents[i - 1].rotation_difference(t)
                normal = (rot @ normal).normalized()
                normal = (normal - t * normal.dot(t)).normalized()
            binorm = t.cross(normal).normalized()
            u = i / total
            ring = []
            for k in range(n):
                a = 2 * math.pi * k / n
                rad = r * (flute(a, u) if flute else 1.0)
                ring.append(bm.verts.new(p + (normal * math.cos(a) + binorm * math.sin(a)) * rad))
            rings.append(ring)
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(n):
                bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
        if cap_start:
            bm.faces.new(rings[0][::-1])
        if cap_end:
            bm.faces.new(rings[-1])
        return self._finish(bm, mat, wobble)

    def cloth(self, grid_fn, mat, nu_hi=36, nv_hi=24, nu_lo=12, nv_lo=8,
              thick=0.024, wobble=0.0, detail_ripple=0.0):
        """Closed solid draped cloth sheet evaluated from grid_fn(u, v) -> (x, y, z)."""
        nu, nv = (nu_hi, nv_hi) if self.hi else (nu_lo, nv_lo)
        pts = [[Vector(grid_fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        norms = [[Vector((0, 0, 1)) for _ in range(nv + 1)] for _ in range(nu + 1)]
        for i in range(nu + 1):
            for j in range(nv + 1):
                du = pts[min(nu, i + 1)][j] - pts[max(0, i - 1)][j]
                dv = pts[i][min(nv, j + 1)] - pts[i][max(0, j - 1)]
                n = du.cross(dv)
                norms[i][j] = n.normalized() if n.length > 1e-6 else Vector((0, 0, 1))
        bm = bmesh.new()
        half = thick * 0.5
        top, bot = [], []
        for i in range(nu + 1):
            rt, rb = [], []
            u = i / nu
            for j in range(nv + 1):
                v = j / nv
                off = 0.0
                if self.hi and detail_ripple:
                    off = detail_ripple * math.sin(u * math.pi * 10 + math.sin(v * math.pi * 3)) * math.sin(v * math.pi)
                p = pts[i][j] + norms[i][j] * off
                rt.append(bm.verts.new(p + norms[i][j] * half))
                rb.append(bm.verts.new(p - norms[i][j] * half))
            top.append(rt)
            bot.append(rb)
        for i in range(nu):
            for j in range(nv):
                bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
                bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
        for i in range(nu):
            bm.faces.new((top[i][0], bot[i][0], bot[i + 1][0], top[i + 1][0]))
            bm.faces.new((top[i][nv], top[i + 1][nv], bot[i + 1][nv], bot[i][nv]))
        for j in range(nv):
            bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]))
            bm.faces.new((top[nu][j], bot[nu][j], bot[nu][j + 1], top[nu][j + 1]))
        return self._finish(bm, mat, wobble)

    def roof(self, center, size, mat, sag=0.14, eave_lift=0.14, thick=0.09,
             tile_cols=16, ridge_mat=None, nu_lo=8, nv_lo=6, finial_lift=None):
        """East Asian curved gabled roof (ridge along X, slopes along +/-Y).

        center sits at the midpoint of the base eave plane; size = (width_x, depth_y, rise_z).
        """
        cx, cy, cz = center
        wx, dy, hz = size
        hx, hy = wx * 0.5, dy * 0.5
        ceramic = mat == 'ql_tile'
        if ceramic:
            thick *= 1.55
            ridge_mat = ridge_mat or 'ql_tile_trim'
            if finial_lift is None:
                finial_lift = thick * .94

        def surface(u, v):
            # u in [0, 1] across X; v in [0, 1] from front eave (-Y) over ridge (0.5) to back eave (+Y)
            sx = (u - 0.5) * 2.0
            sy = (v - 0.5) * 2.0
            t = abs(sy)                        # 0 at ridge, 1 at eave
            curve = (1.0 - t) ** (1.0 + sag * 3.0)
            corner = (sx * sx) * (t * t) * eave_lift
            if ceramic:
                corner += eave_lift * .50 * sx ** 4 * t ** 6
            x = cx + sx * hx * (1.0 + 0.04 * (t * t) * (sx * sx))
            y = cy + sy * hy
            z = cz + hz * curve + corner
            return (x, y, z)

        columns, rows = max(24, tile_cols * 2), 28
        shell = self.cloth(surface, mat, nu_hi=columns, nv_hi=rows,
                           nu_lo=nu_lo, nv_lo=max(nv_lo, 12), thick=thick)
        if self.hi and mat == 'ql_tile':
            mesh = shell.data
            coords = mesh.attributes.new('tile_grid', 'FLOAT_VECTOR', 'POINT')
            for vertex in mesh.vertices:
                across, along = divmod(vertex.index // 2, rows + 1)
                coords.data[vertex.index].vector = (across * tile_cols / columns,
                                                    abs(along - rows / 2) * .5, 1.)
        elif self.hi:
            # Sculpted ceramic pan-and-cover tile ridges seated proportionally to roof thickness so bakes stay silhouette-accurate at any scale.
            rmat = ridge_mat or mat
            r_tile = min(0.026, thick * 0.22)
            r_med = min(0.032, thick * 0.28)
            r_step = min(0.012, thick * 0.12)
            for col in range(tile_cols + 1):
                u = col / tile_cols
                for side in (-1, 1):
                    pts = []
                    steps = 10
                    for s in range(steps + 1):
                        t = s / steps
                        v = 0.5 + side * 0.5 * t
                        p = Vector(surface(u, v))
                        p.z += thick * 0.28
                        pts.append(p)
                    self.tube(pts, r_tile, mat, segs_hi=10, segs_lo=6, subdiv_hi=1)
                    # Round drip-end tile medallion seated flush at the eave.
                    end = pts[-1]
                    self.rod(end + Vector((0, -side * r_med * 0.28, -r_tile * 0.20)),
                             (0, side, -0.35), r_med * 0.85, r_med * 0.70, rmat, bevel=min(0.004, r_med * 0.12))
            # Horizontal roof tile step rows across both slopes for crisp shadow bands.
            for side in (-1, 1):
                for row in range(1, 7):
                    t = row / 7.0
                    v = 0.5 + side * 0.5 * t
                    pts = [Vector(surface(i / 10, v)) + Vector((0, 0, thick * 0.38)) for i in range(11)]
                    self.tube(pts, r_step, mat, segs_hi=6, segs_lo=4, subdiv_hi=1)
        if ceramic:
            radius = thick * .66
            for edge in (0., 1.):
                for side in (-1, 1):
                    rim = [Vector(surface(edge, .5 + side * step / 16))
                           + Vector((0, 0, thick * .22)) for step in range(9)]
                    self.tube(rim, [thick * .56] * 8 + [thick * .68], ridge_mat,
                              segs_hi=12, segs_lo=6, subdiv_hi=1)
            crest = cz + hz + thick * .62
            self.tube([(cx + side * hx, cy, crest) for side in (-1, 1)],
                      radius, ridge_mat, segs_hi=16, segs_lo=8)
            for side in (-1, 1):
                tip = [(cx + side * (hx + offset * thick), cy, crest + lift * finial_lift)
                       for offset, lift in ((-1.2, 0), (-.35, .07), (.22, .42), (.48, 1))]
                self.tube(tip, [radius * scale for scale in (1.04, 1.36, 1.24, .83)],
                          ridge_mat, segs_hi=16, segs_lo=8, subdiv_hi=1)
            return shell
        # Main ridge beam along the top crest (present in both hi and lo for silhouette!).
        r_ridge = min(0.068, thick * 0.72)
        r_end = min(0.090, thick * 0.92)
        rpts = [Vector(surface(i / 8, 0.5)) + Vector((0, 0, thick * 0.52 + r_ridge * 0.55 + r_ridge * 0.45 * ((i / 4 - 1) ** 2))) for i in range(9)]
        self.tube(rpts, [r_end if i in (0, 8) else r_ridge for i in range(9)],
                  ridge_mat or mat, segs_hi=14, segs_lo=6, subdiv_hi=2)
        return shell

    def stone(self, center, size, mat, cuts=8, seed=0, wobble=0.015, flat_bottom=True, turn=None, subdiv=2):
        """Chipped, faceted weathered stone block. Uses identical base topology in hi/lo so bake rays never miss."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=0.58)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        for i in range(cuts):
            a = (seed * 1.618 + i * 2.399963) % (2 * math.pi)
            el = 0.15 + 0.65 * (((seed * 7 + i * 13) % 17) / 17.0)
            n = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))).normalized()
            dist = 0.40 + 0.08 * (((seed * 11 + i * 5) % 11) / 11.0)
            co = Vector((n.x * size[0] * dist, n.y * size[1] * dist, n.z * size[2] * dist))
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=n, clear_outer=True)['geom_cut']
            edges = [e for e in cut if isinstance(e, bmesh.types.BMEdge)]
            if edges:
                bmesh.ops.contextual_create(bm, geom=edges)
        if flat_bottom:
            zmin = -size[2] * 0.45
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zmin), plane_no=(0, 0, -1), clear_outer=True)['geom_cut']
            edges = [e for e in cut if isinstance(e, bmesh.types.BMEdge)]
            if edges:
                bmesh.ops.contextual_create(bm, geom=edges)
            actual_min = min(v.co.z for v in bm.verts)
            bmesh.ops.translate(bm, vec=(0, 0, -size[2] * 0.5 - actual_min), verts=bm.verts)
        self._soften(bm, min(size) * 0.025)
        rot = turn or Matrix.Identity(4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot, verts=bm.verts)
        return self._finish(bm, mat, wobble)

    def crag(self, base_center, size, mat, sides=7, tiers=4, seed=0, lean=(0.0, 0.0),
             tilt_top=0.22, wobble=0.02, turn=None):
        """Layered angular Chinese shanshui rock/cliff formation with flat bottom at base_center.z.

        Shares exact polyhedron skeleton between hi and lo (hi adds bevels & strata ridges) so bakes have 0 misses.
        """
        wx, wy, hz = size
        rx, ry = wx * 0.5, wy * 0.5
        bm = bmesh.new()
        # Deterministic irregular angular rock footprint radii.
        angles = [2 * math.pi * k / sides + 0.18 * math.sin(seed * 3.1 + k * 2.7) for k in range(sides)]
        radii_base = [0.76 + 0.28 * (0.5 + 0.5 * math.sin(seed * 1.9 + k * 2.31)) for k in range(sides)]
        rings = []
        for t_idx in range(tiers + 1):
            u = t_idx / tiers
            # Stepped shanshui rock profile: broad anchored base, crisp terraced ledges, chiseled summit crest.
            taper = (1.0 - 0.62 * (u ** 1.25)) * (1.0 - 0.08 * math.sin(u * math.pi * 3.0 + seed))
            ox = lean[0] * (u ** 1.3)
            oy = lean[1] * (u ** 1.3)
            ring = []
            for k, (a, rb) in enumerate(zip(angles, radii_base)):
                # Subtle angular facet pinch per tier creates crisp stratified crag planes.
                strata_var = 0.88 + 0.22 * (0.5 + 0.5 * math.cos(seed * 2.3 + k * 1.7 + t_idx * 1.4))
                r = rb * taper * (1.0 if t_idx == 0 else strata_var)
                x = ox + rx * r * math.cos(a)
                y = oy + ry * r * math.sin(a)
                # Keep bottom ring strictly flat at z=0; slant upper strata tiers for painterly mountain peak.
                z = 0.0 if t_idx == 0 else hz * u * (1.0 + tilt_top * (math.cos(a - seed) * 0.5) * u)
                ring.append(bm.verts.new((x, y, max(0.0, z))))
            rings.append(ring)
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(sides):
                bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        if self.hi:
            # Crisp hand-chiseled bevels along crag ridges so ink edge lines catch every rocky arris!
            self._soften(bm, min(wx, wy, hz) * 0.022)
        rot = turn or Matrix.Identity(4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(base_center) @ rot, verts=bm.verts)
        return self._finish(bm, mat, wobble)

    def leaf_card(self, center, width, height, uv_rect, mat, yaw=0.0, pitch=0.0,
                  roll=0.0, arch=0.18, droop=0.16, normal_center=None):
        """Gently domed 2x2 alpha foliage card (8 tris) with explicit UVs and soft canopy normals."""
        u0, v0, u1, v1 = uv_rect
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new('UVMap')
        rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y')
        grid = []
        for i in range(3):
            row = []
            fx = (i - 1)             # -1, 0, +1
            for j in range(3):
                fy = (j - 1)         # -1, 0, +1
                r2 = fx * fx + fy * fy
                z = arch * (1.0 - 0.5 * r2) - droop * (0.25 * r2 * r2)
                p = Vector((fx * width * 0.5, fy * height * 0.5, z))
                row.append(bm.verts.new(Vector(center) + (rot @ p)))
            grid.append(row)
        us = (u0, (u0 + u1) * 0.5, u1)
        vs = (v0, (v0 + v1) * 0.5, v1)
        for i in range(2):
            for j in range(2):
                f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
                uvs = ((us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1]))
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv
        mesh = bpy.data.meshes.new(f'{self.part}_{mat}')
        bm.to_mesh(mesh)
        bm.free()
        mesh.shade_smooth()
        if normal_center is not None:
            # Blend vertex normals radially outward/upward from canopy center so leaf clusters shade as soft clouds.
            c = Vector(normal_center)
            mesh.calc_normals_split() if hasattr(mesh, 'calc_normals_split') else None
            loop_normals = []
            for poly in mesh.polygons:
                for li in poly.loop_indices:
                    v = mesh.vertices[mesh.loops[li].vertex_index].co
                    d = (v - c)
                    d.z = max(0.35, d.z + 1.2)
                    loop_normals.append(d.normalized())
            mesh.normals_split_custom_set(loop_normals)
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj['mat'] = mat
        bpy.context.scene.collection.objects.link(obj)
        self.parts[self.part]['objects'].append(obj)
        return obj

    def crystal_cluster(self, center, specs, mat, sides=6, wobble=0.005):
        """Faceted hexagonal spirit-crystal cluster. Each spec is (ox, oy, oz, rad, height, tilt_x, tilt_y, yaw)."""
        cx, cy, cz = center
        objs = []
        for ox, oy, oz, rad, height, tx, ty, yaw in specs:
            bm = bmesh.new()
            tip_h = height * 0.24
            shaft_h = height - tip_h
            b_ring = [bm.verts.new((rad * math.cos(2 * math.pi * i / sides),
                                    rad * math.sin(2 * math.pi * i / sides), 0.0)) for i in range(sides)]
            t_ring = [bm.verts.new((rad * 0.84 * math.cos(2 * math.pi * i / sides),
                                    rad * 0.84 * math.sin(2 * math.pi * i / sides), shaft_h)) for i in range(sides)]
            apex = bm.verts.new((0.0, 0.0, height))
            bm.faces.new(b_ring[::-1])
            for i in range(sides):
                j = (i + 1) % sides
                bm.faces.new((b_ring[i], b_ring[j], t_ring[j], t_ring[i]))
                bm.faces.new((t_ring[i], t_ring[j], apex))
            if self.hi:
                self._soften(bm, rad * 0.08)
            rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tx, 4, 'X') @ Matrix.Rotation(ty, 4, 'Y')
            bmesh.ops.transform(bm, matrix=Matrix.Translation((cx + ox, cy + oy, cz + oz)) @ rot, verts=bm.verts)
            objs.append(self._finish(bm, mat, wobble))
        return objs

    def pine_pad(self, center, rx, ry, hz, mat, seed=0, sides=9, wobble=0.015):
        """Stylized layered shanshui pine canopy cloud pad (solid low-poly cluster, zero alpha overdraw)."""
        bm = bmesh.new()
        rings_spec = [(0.55, 0.0), (0.98, 0.28), (0.86, 0.72), (0.42, 1.0)]
        rings = []
        for r_idx, (rf, zf) in enumerate(rings_spec):
            ring = []
            for k in range(sides):
                a = 2 * math.pi * k / sides + 0.14 * math.sin(seed * 2.7 + k * 1.9)
                lobe = 0.84 + 0.22 * (0.5 + 0.5 * math.cos(seed * 1.7 + k * 2.4 + r_idx * 0.7))
                x = rx * rf * lobe * math.cos(a)
                y = ry * rf * lobe * math.sin(a)
                z = hz * zf * (0.92 + 0.14 * math.sin(seed * 3.1 + k * 2.1))
                ring.append(bm.verts.new((x, y, z)))
            rings.append(ring)
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(sides):
                bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        if self.hi:
            self._soften(bm, min(rx, ry, hz) * 0.06)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center), verts=bm.verts)
        return self._finish(bm, mat, wobble)

    def collar(self, center, radius, width, mat, sides=16):
        self.lathe([(radius-width, 0), (radius, -width), (radius+width, 0), (radius, width)],
                   mat, sides, sides, center=center, closed=True)

    def lotus_inlay(self, center, radius, mat, petals=8, width=.017):
        cx, cy, level = center
        for index in range(petals):
            angle = math.tau * index / petals
            points = [(cx + radius * span * math.cos(angle + offset / petals),
                       cy + radius * span * math.sin(angle + offset / petals), level)
                      for span, offset in ((.23, 0), (.64, -1.7), (1, 0), (.64, 1.7), (.29, .2))]
            self.tube(points, width, mat, segs_lo=4, segs_hi=8, subdiv_hi=1)

    def tile_panel(self, size, height, columns=10, rows=8):
        width, depth = size
        def surface(across, along):
            return ((across - .5) * width, (along - .5) * depth, height*.5)

        shell = self.cloth(surface, 'ql_tile', nu_hi=columns*2, nv_hi=rows*2,
                           nu_lo=2, nv_lo=2, thick=height)
        if self.hi:
            grid = shell.data.attributes.new('tile_grid', 'FLOAT_VECTOR', 'POINT')
            for vertex in shell.data.vertices:
                across, along = divmod(vertex.index // 2, rows*2 + 1)
                grid.data[vertex.index].vector = (across*.5, along*.5, 1.)
        for index in range(columns):
            offset = width * ((index + .5) / columns - .5)
            self.tube([(offset, -depth/2, height), (offset, depth/2, height)],
                      .029, 'ql_tile_trim', segs_lo=6, segs_hi=10)

    def stone_plinth(self, cells, span, top, tufts):
        """Qinglu paving with inset joints and clipped, staggered edges."""
        rng = random.Random(317)
        cols, rows = (count * 4 for count in cells)
        pitch = span / 4
        for row in range(rows):
            left = -cols * pitch / 2
            for col in range(cols):
                right = (col + 1 - cols / 2) * pitch
                if col < cols - 1:
                    right += pitch * rng.uniform(-.21, .21)
                front = (row - rows / 2) * pitch + .006
                back = front + pitch - .012
                west, east = left + .006, right - .006
                left = right
                if not col:
                    west += rng.uniform(.01, .07)
                if col == cols - 1:
                    east -= rng.uniform(.01, .07)
                if not row:
                    front += rng.uniform(.01, .07)
                if row == rows - 1:
                    back -= rng.uniform(.01, .07)
                cut = rng.uniform(.024, .055)
                outline = [(west+cut, front), (east-cut, front), (east, front+cut),
                           (east, back-cut), (east-cut, back), (west+cut, back),
                           (west, back-cut), (west, front+cut)]
                bm = bmesh.new()
                height = top + rng.uniform(-.005, .005)
                bottom, rim = [[bm.verts.new((px, py, level)) for px, py in outline]
                               for level in (0., height)]
                bm.faces.new(bottom[::-1])
                bm.faces.new(rim)
                for index in range(8):
                    bm.faces.new((bottom[index-1], bottom[index], rim[index], rim[index-1]))
                self._soften(bm, .009)
                self._finish(bm, 'ql_stone')
        for seed, (px, py) in enumerate(tufts):
            if cols * pitch / 2 - abs(px) < rows * pitch / 2 - abs(py):
                py = max(-rows // 2 + 1, min(rows // 2 - 1, round(py / pitch))) * pitch
            else:
                px = max(-cols // 2 + 1, min(cols // 2 - 1, round(px / pitch))) * pitch
            self.stone((px + .069, py, top + .019), (.118, .09, .075), 'ql_stone',
                       seed=seed, cuts=0, subdiv=1, wobble=0, flat_bottom=False)
            for blade in range(20):
                angle = blade * 2.4 + seed
                reach = rng.uniform(.075, min(.19, cols * pitch / 2 - abs(px) - .01,
                                                rows * pitch / 2 - abs(py) - .01))
                height = rng.uniform(.16, .265) - .42 * (reach - .075)
                points = [(px + math.cos(angle) * reach * spread,
                           py + math.sin(angle) * reach * spread, top + height * rise)
                          for spread, rise in ((.32, -.15), (.57, .62), (1., 1.))]
                self.tube(points, [.027, .045, .006], 'ql_grass', segs_hi=4, segs_lo=4)

    def sack(self, center, size, mat, turn=None, wobble=0.008, tie_mat=None):
        """Plump cinched grain/rice sack resting cleanly at center.z."""
        rx, ry, hz = size[0] * 0.5, size[1] * 0.5, size[2]
        prof = [(0., .86, .03), (.105, 1., .055), (.24, .95, .035), (.47, .99, .045),
                (.67, .86, .075), (.78, .56, .14), (.85, .205, .05),
                (.90, .23, .12), (.97, .43, .22)]
        n = 24 if self.hi else 16
        bm = bmesh.new()
        rings = []
        rot = turn or Matrix.Identity(4)
        for level, radius, depth in prof:
            ring = []
            for index in range(n):
                angle = math.tau * index / n
                cosine, sine = math.cos(angle), math.sin(angle)
                fold = math.sin(6 * angle + level * 3)
                scale = radius * (1 + depth * fold + .045 * math.sin(3 * angle))
                scale /= (cosine**4 + sine**4)**.25
                ripple = .025 * (fold if level > .9 else sine) if level else 0.
                ring.append(bm.verts.new((rx * (scale * cosine + .19 * level**2),
                                          ry * scale * sine, hz * (level + ripple))))
            rings.append(ring)
        if tie_mat:
            knot = Vector(center) + rot @ Vector((rx * .145, 0., hz * .865))
            self.lathe([(.23 * rx, -.034 * hz), (.31 * rx, 0.), (.24 * rx, .036 * hz)],
                       tie_mat, center=knot, turn=rot, segs_hi=12, segs_lo=8)
            for side in (-1, 1):
                tail = [knot + rot @ Vector((side * rx * offset, -ry * reach, -hz * drop))
                        for offset, reach, drop in ((0., .24, 0.), (.15, .56, .045), (.24, .81, .15))]
                self.tube(tail, .055 * rx, tie_mat, segs_hi=6, segs_lo=4)
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        rot = turn or Matrix.Identity(4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot, verts=bm.verts)
        return self._finish(bm, mat, wobble)
