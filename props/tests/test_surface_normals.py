"""Curved shells should shade continuously across a UV seam and stop at a lip."""
import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'creature'))
from meshkit import Builder, corner_normals


class SurfaceNormals(unittest.TestCase):
    def test_uv_seam_and_sharp_lip(self):
        v = np.array([[0,0,0], [1,0,0], [0,1,0], [0,1,0], [1,0,0], [1,1,.2], [0,0,1]], float)
        f = np.array([[0,1,2], [3,4,5], [0,2,6]])
        b = Builder({})
        b._add(v, f, np.arange(14).reshape(7,2), 'root', 'stone', n=np.tile([1.,0,1], (7,1)))
        part = b.parts[0]
        old = {k:part[k][part['f']] for k in ('v','uv')}
        b.smooth_part(0, 45)
        for key in old:
            np.testing.assert_array_equal(part[key][part['f']], old[key])
        n = part['n'][part['f']]
        np.testing.assert_allclose(n[0,2], n[1,0])
        np.testing.assert_allclose(n[2,0], [1,0,0], atol=1e-6)
        self.assertLess(n[0,2,0], -.01)
        np.testing.assert_allclose(np.linalg.norm(n,axis=2), 1, atol=1e-6)

    def test_control_on_second_creature(self):
        from load import design
        giant = design('ink_stone_giant')
        builder = Builder(giant.COLORS)
        giant.block(builder, (0, 0, 0), (.7, .84, .56), 'chest', 'stone', seed=30)
        part = builder.parts[0]
        before = part['v'][part['f']].copy()
        builder.smooth_part(crease_deg=44)
        np.testing.assert_array_equal(before, part['v'][part['f']])
        np.testing.assert_allclose(np.linalg.norm(part['n'],axis=1), 1, atol=1e-6)
        face = np.cross(before[:,1]-before[:,0], before[:,2]-before[:,0])
        self.assertTrue((np.einsum('ij,ij->i',face,part['n'][part['f']].sum(1))>0).all())

    def test_reject_invalid_geometry(self):
        for bad in [np.zeros((1,3,3)), np.full((1,3,3),np.inf), np.zeros((2,2))]:
            with self.assertRaises(ValueError):
                corner_normals(bad)
        with self.assertRaises(ValueError):
            corner_normals(np.eye(3)[None], -10)

