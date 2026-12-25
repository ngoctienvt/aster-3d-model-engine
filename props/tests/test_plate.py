"""Solid armour plates: thick, closed at the edge, facing outwards on both sides of the body."""
import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'forge'))
import knight_set  # noqa: E402
import verify  # noqa: E402
from glb import Part  # noqa: E402
from plate import plate  # noqa: E402


def sheet(side):
    x, y = np.meshgrid(np.linspace(0, 20, 21) * side, np.linspace(100, 130, 31))
    return np.stack([x, y, np.zeros_like(x)], -1)


class PlateTest(unittest.TestCase):
    def test_plate_has_real_thickness_and_a_sunk_panel(self):
        part = Part('trial')
        plate(part, sheet(1), 'Chest', np.array([10., 115., -50.]), thick=.8, sunk=.3)
        z = np.concatenate([s[0][:, 2] for s in part.surfaces['plate']]) * 100
        self.assertAlmostEqual(z.max(), .8, 3)
        self.assertLess(z.min(), 0)
        self.assertTrue(np.isclose(z, .5, atol=1e-3).any())

    def test_plate_mirrored_side_faces_outwards_too(self):
        for side in (1, -1):
            part = Part('trial')
            plate(part, sheet(side), 'Chest', np.array([10. * side, 115., -50.]))
            for p, n, *_, tris in part.surfaces['plate']:
                a, b, c = p[tris].transpose(1, 0, 2)
                self.assertGreaterEqual((np.cross(b - a, c - a) * n[tris[:, 0]]).sum(1).min(), -1e-12)
                self.assertGreater(n[:, 2].mean(), -.01)

    def test_knight_pieces_are_valid_and_stay_inside_the_triangle_budget(self):
        total = 0
        with tempfile.TemporaryDirectory() as folder:
            for name, make in knight_set.PARTS.items():
                part = Part(name)
                part.hand = 'plate'
                make(part)
                path = Path(folder) / (name + '.glb')
                total += part.save(path)['triangles']
                verify.read(path)
        self.assertLess(total, 115000)           # The pieces it stands in for add up to 98536.


if __name__ == '__main__':
    unittest.main()
