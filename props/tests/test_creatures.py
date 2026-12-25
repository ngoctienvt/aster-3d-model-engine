"""Engine checks for creatures: python -m unittest discover -s props/tests -v

Uses the committed models, so nothing has to be rebuilt. Damaged copies live in memory only.
"""
import re
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / d) for d in ('creature', 'fit', 'judge')]
import judge                                    # noqa: E402
import measure                                  # noqa: E402
import compare                                  # noqa: E402
import strokes                                  # noqa: E402
import parts                                    # noqa: E402
import surface                                  # noqa: E402
from cards import card, ranked, verdict         # noqa: E402
from glb import Glb, with_closed_jaw            # noqa: E402
from load import CHARACTERS, Character, design, load  # noqa: E402
from sheet import Sheet                         # noqa: E402
from warp import Lattice, Warp                  # noqa: E402

NAMES = sorted(p.parent.name for p in CHARACTERS.glob('*/creature.py'))


def bend(seed=0, size=.02):
    g = Lattice((0, -.8, 0), (.45, .9, 1.2), .3)
    g.offsets[:] = np.random.default_rng(seed).normal(size=g.offsets.shape) * size
    return Warp([g])


def cloud(n=4000, seed=1):
    return (np.random.default_rng(seed).random((n, 3)) * [.4, 1.5, 1.1] + [0, -.7, .02]).astype(np.float32)


class WarpRules(unittest.TestCase):
    def test_forward_undoes_back(self):
        w, P = bend(), cloud(300)
        self.assertLess(np.abs(w.back(w.forward(P)) - P).max(), 1e-4)

    def test_both_sides_stay_mirrored(self):
        w, P = bend(), cloud(50)
        flip = np.array([-1, 1, 1])
        np.testing.assert_allclose(w.forward(P * flip), w.forward(P) * flip, atol=1e-9)

    def test_middle_plane_and_floor_hold(self):
        w, P = bend(), cloud(200).astype(float)
        self.assertEqual(np.abs(w.back(P * [0, 1, 1])[:, 0]).max(), 0)
        self.assertEqual(np.abs(w.back(P * [1, 1, 0])[:, 2]).max(), 0)

    def test_table_and_compiled_sums_agree(self):
        g, P = bend().lattices[0], cloud(500).astype(float)
        index, weight = g.basis(P)
        slow = (g.offsets.reshape(-1, 3)[index] * weight[:, :, None]).sum(1) * g.hold(P)
        np.testing.assert_allclose(g.move(P), slow, atol=1e-12)

    def test_saved_file_gives_the_same_shape(self):
        w, P = bend(), cloud(200)
        self.assertLess(np.abs(Warp.from_json(w.to_json()).back(P) - w.back(P)).max(), 2e-5)

    def test_folded_space_is_refused(self):
        g = Lattice((0, -.8, 0), (.45, .9, 1.2), .3)
        g.offsets[2, 3:5, 2:4] = [[[0, .9, 0]] * 2, [[0, -.9, 0]] * 2]
        self.assertLess(Warp([g]).squeeze((0, -.8, 0), (.4, .8, 1.1))[0], 0)


class StrokeRules(unittest.TestCase):
    CHEEK = {'id': 'cheek', 'kind': 'raise', 'points': [[.2, -.36, .70], [.22, -.33, .66]], 'radius': .04, 'depth': .01}

    def test_only_its_own_area_changes(self):
        P = cloud(20000)
        for kind in strokes.KINDS:
            s = {**self.CHEEK, 'kind': kind, 'normal': [1, -1, 0]}
            before, after = load('jade_tiger').shape(P), Character(design('jade_tiger'), load('jade_tiger').warp, [s]).shape(P)
            rest = load('jade_tiger').rest(P)
            outside = strokes.distance(rest, s['points']) >= s['radius']
            np.testing.assert_array_equal(before[outside], after[outside])
        raised = Character(design('jade_tiger'), None, [self.CHEEK]).shape(np.array([[.2, -.36, .70]], np.float32))
        self.assertAlmostEqual(float(load('jade_tiger', False).shape(np.array([[.2, -.36, .70]], np.float32))[0] - raised[0]), .01, places=5)

    def test_bad_strokes_are_refused(self):
        for change in ({'kind': 'melt'}, {'radius': .003}, {'depth': .2}, {'points': [[0, 0]]}, {'id': ''}):
            with self.assertRaises(ValueError):
                strokes.validate([{**self.CHEEK, **change}])


class CardRules(unittest.TestCase):
    GOOD = dict(id='tail', where='tail', view='side', expect='3 tips', seen='0 tips', severity='block', lever='tail()')

    def test_taste_words_and_missing_facts_are_refused(self):
        card(**self.GOOD)
        for change in ({'seen': 'xấu quá'}, {'lever': ''}, {'severity': 'bad'}):
            with self.assertRaises(ValueError):
                card(**{**self.GOOD, **change})

    def test_blocking_card_comes_first_and_fails(self):
        rows = [card(**{**self.GOOD, 'id': 'a', 'severity': 'note'}), card(**self.GOOD)]
        self.assertEqual(ranked(rows)[0]['id'], 'tail')
        self.assertFalse(verdict(rows)['passed'])


class Judge(unittest.TestCase):
    """The tiger as delivered, and three copies damaged in a known place."""
    @classmethod
    def setUpClass(cls):
        name = 'jade_tiger'
        cls.sheet = Sheet(CHARACTERS / name)
        cls.glb = Glb(ROOT / 'props' / 'out' / name / f'{name}.glb')
        cls.spec = load(name, judge.was_fitted(ROOT / 'props' / 'out' / name / f'{name}.glb'))
        cls.pieces = with_closed_jaw(cls.glb, np.array(cls.spec.JAW), cls.spec.JAW_OPEN * 1.09)
        cls.images = judge.pictures(cls.glb)

    def blocked(self, pieces=None, images=None):
        f = judge.facts(self.spec, self.sheet, self.glb, pieces or self.pieces, images or self.images)
        return {c['id'] for c in judge.faults(f, self.sheet) if c['severity'] == 'block'}

    def test_cut_tail_tip_is_found(self):
        goal = max(measure.both_sides(self.spec.tips()), key=lambda p: p[1])
        skin = dict(self.pieces[0], v=self.pieces[0]['v'].copy())
        near = np.linalg.norm(skin['v'] - goal, axis=1) < .05
        skin['v'][near] = skin['v'][near] * .3 + skin['v'][near].mean(0) * .7 - [0, 0, .02]
        self.assertIn('tips-lost', self.blocked([skin, *self.pieces[1:]]) - self.blocked())

    def test_judge_pinched_tail_is_found(self):
        a, b = (np.array(p) for p in next(r[2:] for r in self.spec.BONES if r[0] == 'tail2'))
        c, d = a * .5 + b * .5, (b - a) / np.linalg.norm(b - a)
        skin = dict(self.pieces[0], v=self.pieces[0]['v'].copy())
        out = skin['v'] - c
        along = out @ d
        ring = (np.linalg.norm(out, axis=1) < .075) & (np.abs(along) < .05)
        skin['v'][ring] -= .5 * (out[ring] - along[ring, None] * d)
        self.assertIn('thin-tail2', self.blocked([skin, *self.pieces[1:]]) - self.blocked())

    def test_moved_eye_is_found(self):
        eye = dict(self.pieces[1], v=self.pieces[1]['v'] + [0, 0, .055])
        self.assertIn('eye-place', self.blocked([self.pieces[0], eye]) - self.blocked())

    def test_wrong_body_colour_is_found(self):
        k = self.pieces[0]['material']
        body, wrong = self.spec.COLORS['body'], self.spec.COLORS['jade']
        img = self.images[k].copy()
        img[np.abs(img - body).max(2) < .12] = wrong
        self.assertTrue(any(c.startswith('colour-') and c.endswith('-jade') for c in self.blocked(images={**self.images, k: img}) - self.blocked()))

    def test_judge_torn_skin_and_dense_mesh_block_delivery(self):
        facts = judge.facts(self.spec, self.sheet, self.glb, self.pieces, self.images)
        skin = self.glb.pieces()[0]
        torn = dict(skin, f=skin['f'].copy())
        torn['f'][:20] = torn['f'][:20, ::-1]
        before = measure.shells(skin)['folded']
        after = measure.shells(torn)
        bad = {**facts, 'skin': {**facts['skin'], 'folded': after['folded']}, 'budget': {**facts['budget'], 'triangles': 124836}}
        blocked = {c['id'] for c in judge.faults(bad, self.sheet) if c['severity'] == 'block'}
        self.assertGreaterEqual(after['folded'], before + 10)
        self.assertLessEqual({'skin-folded', 'triangles'}, blocked)


class Surface(unittest.TestCase):
    def test_surface_flat_square_tangent_follows_u(self):
        v = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], float)
        f, n = np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0, 0, 1.], (4, 1))
        t, sign = surface.corner_tangents(v, n, f, v[f][:, :, :2])
        np.testing.assert_allclose(t, np.broadcast_to([1, 0, 0], t.shape), atol=1e-9)
        self.assertEqual(sign.tolist(), [1, 1])
        mirrored = v[f][:, :, :2] * [-1, 1]
        t, sign = surface.corner_tangents(v, n, f, mirrored)
        np.testing.assert_allclose(t, np.broadcast_to([-1, 0, 0], t.shape), atol=1e-9)
        self.assertEqual(sign.tolist(), [-1, -1])

    def test_surface_unchanged_normal_packs_to_flat_blue(self):
        n, t = np.array([[0, 0, 1.]]), np.array([[1., 0, 0]])
        np.testing.assert_allclose(surface.tangent_space(n, n, t, np.ones(1)), [[.5, .5, 1]])

    def test_surface_roughness_restores_character_colours(self):
        spec = load('jade_tiger')
        before = {k: v.copy() for k, v in spec.COLORS.items()}
        r = surface.roughness(spec, spec.paint, cloud(500))
        self.assertLessEqual(r.max(), surface.FUR + 1e-6)
        for k, v in before.items():
            np.testing.assert_array_equal(spec.COLORS[k], v)


class Parts(unittest.TestCase):
    LINE = [(.05, 0, .1, .01), (.08, .05, .2, .008), (.08, .12, .3, .002)]

    def test_parts_tube_is_closed_and_faces_outwards(self):
        v, n, f, at = parts.tubular(self.LINE, 8, 4)
        e = np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1)
        self.assertEqual(set(np.unique(e, axis=0, return_counts=True)[1]), {2})
        flat = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        self.assertTrue((np.einsum('ij,ij->i', flat, n[f].sum(1)) > 0).all())
        self.assertTrue((at >= 0).all() and (at <= 1).all())

    def test_parts_side_piece_is_mirrored_with_its_faces_turned(self):
        class Spec:
            PARTS = [dict(line=self.LINE, colours=('a', 'b'), bones=('head',))]
        (v, _, f, *_), (w, _, g, _, _, side) = parts.pieces(Spec)
        np.testing.assert_allclose(w, v * [-1, 1, 1])
        np.testing.assert_array_equal(g, f[:, ::-1])
        self.assertEqual((side, parts.count(Spec)), ('.R', 2))

    def test_parts_strips_never_touch_the_skin_or_each_other(self):
        used = np.zeros((512, 512), bool)
        used[:200] = True
        seen = used.copy()
        for _ in range(4):
            x, y = parts.free_strip(used)
            box = np.s_[y:y + parts.TALL + 2 * parts.GAP, x:x + parts.WIDE + 2 * parts.GAP]
            self.assertFalse(seen[box].any())
            seen[box] = True

    def test_parts_full_picture_is_refused(self):
        with self.assertRaises(SystemExit):
            parts.free_strip(np.ones((256, 256), bool))


class OwnDesign(unittest.TestCase):
    def test_compare_same_model_is_flagged_as_a_copy(self):
        a, b = (Glb(ROOT / 'props' / 'out' / n / f'{n}.glb').pieces() for n in ('jade_tiger', 'dusk_wolf'))
        self.assertGreater(min(compare.alike(a, a).values()), compare.ALIKE)
        self.assertLess(min(compare.alike(a, b).values()), compare.ALIKE)


class Layers(unittest.TestCase):
    def test_shared_code_never_names_a_character(self):
        """Core may show a character in a usage line, never branch on one."""
        for file in [f for d in ('creature', 'fit', 'judge', 'finish') for f in (ROOT / 'props' / d).glob('*.py')] + [ROOT / 'props' / 'make.py']:
            code = re.sub(r'"""[\s\S]*?"""|#[^\n]*', '', file.read_text(encoding='utf8'))
            for name in NAMES:
                self.assertNotIn(name, code, file.name)

    def test_characters_do_not_use_each_other(self):
        for name in NAMES:
            code = (CHARACTERS / name / 'creature.py').read_text(encoding='utf8')
            for other in set(NAMES) - {name}:
                self.assertNotIn(other, code)

    def test_no_fit_and_no_strokes_is_the_design_itself(self):
        P = cloud(3000)
        for name in NAMES:
            np.testing.assert_array_equal(load(name, False).shape(P), design(name).shape(P))

    def test_unknown_or_unsafe_names_stop(self):
        for name in ('../secrets', 'nobody'):
            with self.assertRaises(SystemExit):
                load(name)


if __name__ == '__main__':
    unittest.main()
