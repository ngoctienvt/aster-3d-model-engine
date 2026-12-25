"""Baked wardrobe piece: lighter, same outline, readable pictures. Uses the generator of the real cuirass."""
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / 'tests'), str(ROOT / 'props' / 'finish')]
import check_piece                               # noqa: E402
import piece                                     # noqa: E402


class Piece(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full, cls.light, cls.maps, cls.info, (cls.parts, cls.choice) = piece.bake('cuirass', 1024)

    def test_piece_flat_rows_are_dropped_and_bend_is_kept(self):
        p = np.zeros((9, 5, 3))
        p[..., 0], p[..., 1] = np.meshgrid(np.arange(5.), np.arange(9.))
        p[5:, :, 2] = np.arange(4)[:, None] + 1.
        n = np.zeros_like(p)
        n[..., 2] = 1
        self.assertEqual(piece.kept(p, n, np.full((9, 5), .1), 2).tolist(), [0, 4, 8])

    def test_piece_cuirass_loses_over_half_its_triangles(self):
        count = [sum(len(x[-1]) for s in p.surfaces.values() for x in s) for p in (self.full, self.light)]
        self.assertLess(count[1], count[0] * .45)

    def test_piece_strips_never_share_pixels(self):
        size, _, boxes, turned, at = piece.layout(self.parts, 1024)
        used = np.zeros((1024, 1024), int)
        for (w, h), t, (x, y) in zip(boxes, turned, at):
            w, h = (h, w) if t else (w, h)
            used[y - piece.GAP:y + h + piece.GAP, x - piece.GAP:x + w + piece.GAP] += 1
        self.assertEqual(used.max(), 1)

    def test_piece_uv_stays_inside_the_atlas(self):
        uv = np.concatenate([x[3] for m in piece.detail.KINDS for x in self.light.surfaces[m]])
        self.assertGreaterEqual(uv.min(), 0)
        self.assertLessEqual(uv.max(), 1)

    def test_piece_untouched_materials_stay_the_same(self):
        for m in ('ink', 'crystal'):
            for a, b in zip(self.full.surfaces[m], self.light.surfaces[m]):
                np.testing.assert_array_equal(a[0], b[0])

    def test_piece_normal_solver_returns_the_wanted_direction(self):
        rng = np.random.default_rng(3)
        n = piece.unit(rng.normal(size=(50, 3)))
        a = piece.unit(np.cross(n, rng.normal(size=(50, 3))))
        b, want = np.cross(n, a), piece.unit(n + .4 * a - .2 * np.cross(n, a))
        x = piece.solved((a * 30, b * 30, n), want, 100, 100)
        np.testing.assert_allclose(piece.unit(a * x[:, :1] + b * x[:, 1:2] + n * x[:, 2:]), want, atol=1e-6)

    def test_piece_outline_holds_in_motion_and_on_every_body(self):
        self.assertLess(check_piece.check('cuirass')['outline_worst'], .01)


if __name__ == '__main__':
    unittest.main()
