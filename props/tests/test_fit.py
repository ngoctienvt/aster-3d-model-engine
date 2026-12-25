"""Bend the tiger by a known amount, draw it, and check that the solver finds the way back."""
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'fit', 'judge')]
import solve                                    # noqa: E402
from load import Character, design              # noqa: E402
from warp import Lattice, Warp                  # noqa: E402


class Drawn:
    """Stands in for a design sheet: exact outlines of a bent creature."""
    def __init__(self, rest, warp, marks):
        self.views = {'front': {'yaw': 0, 'symmetric': True, 'landmarks': {}}, 'side': {'yaw': 90, 'landmarks': {}}}
        self.rest, self.warp = rest, warp
        for name, v in self.views.items():
            right, _ = solve.axes(v['yaw'])
            v['landmarks'] = {k: (float(p @ right), float(p[2])) for k, p in marks.items()}

    def usable(self, view, z):
        return z >= 0

    def height(self, view):
        return 1.1

    def point(self, view, pixel):
        return np.array(pixel)

    def sample(self, view, u, z):
        right, back = solve.axes(self.views[view]['yaw'])
        base = u.reshape(-1, 1) * right + z.reshape(-1, 1) * np.array([0, 0, 1.])
        near = np.full(len(base), 9.)
        for depth in np.arange(-.85, .85, .012):
            P = base + depth * back
            near = np.minimum(near, self.rest.distance(self.warp.back(np.abs(P) * [1, 0, 0] + P * [0, 1, 1])))
        return (near < 0).reshape(u.shape)


class Solver(unittest.TestCase):
    def test_solver_known_bend_is_recovered(self):
        # Arrange: head higher and further forward, body wider, about 5% of the height.
        module = design('jade_tiger')
        rest, g = solve.Rest(module, .009), Lattice((0, -.8, 0), (.45, .9, 1.2), .4)
        g.offsets[:, :3, 3:] = [0, .045, -.045]
        g.offsets[2:, :, :3] = [-.03, 0, 0]
        goal = Warp([g])
        bent = Character(module, goal)
        sheet = Drawn(rest, goal, {'eye': np.array(bent.EYE['centre']), 'nose': np.array(bent.NOSE[0])})
        # Act
        levels, solve.LEVELS = solve.LEVELS, ((.30, .02, 8),)
        try:
            _, before, after, _ = solve.solve(module, sheet, log=lambda *_: None)
        finally:
            solve.LEVELS = levels
        # Assert
        self.assertGreater(max(before['landmarks'].values()), .04)
        self.assertLess(max(after['landmarks'].values()), .01)
        self.assertGreater(min(after['overlap'].values()), .97)
        self.assertEqual((after['pieces'], after['buried_tips']), (1, 0))

    def test_worse_result_is_refused_with_reasons(self):
        good = {'overlap': {'front': .95}, 'landmarks': {'front.eye': .01}, 'buried_tips': 0, 'pieces': 1, 'thinnest': [1., 'tail1@0.5'], 'volume': [.8, 1.2]}
        self.assertEqual(solve.worse(good, good), [])
        bad = {'overlap': {'front': .90}, 'landmarks': {'front.eye': .05}, 'buried_tips': 2, 'pieces': 3, 'thinnest': [.6, 'tail1@0.5'], 'volume': [-.1, 1.2]}
        self.assertEqual(len(solve.worse(good, bad)), 6)


if __name__ == '__main__':
    unittest.main()
