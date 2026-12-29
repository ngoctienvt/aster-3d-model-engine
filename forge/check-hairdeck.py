"""Offline contract tests. Synthetic sections exercise the real mesh, rig and exporters."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from anime_assets import ROOT, bake_assets, inherit, verify_cut
from anime_input import describe, validate
from anime_options import initial, local_change, style
from glb import Part
from hairdeck_author import rank
from hairdeck_material import PRESETS, ensure_strand_map, resolve_hair_material
from hairdeck_mesh import CENTER, PROXY, SCALE, fit, make, section
from hairdeck_source import PIECE, read_cards
from rig import NAMES
from three_glb import assemble
from three_session import catalog
from verify import decode, read


def card(points, shape='square'):
    # Analytic sections in centimetres with a known anchor and a two-tone tip.
    xyz = (np.array(points)-CENTER)/SCALE+PROXY
    return {'shape': shape, 'seq': [[*p, .016, .005, 1., 0., 0.] for p in xyz],
            'colors': [[.1, .1, .2], [.1, .6, .8]]}


FRONT = card([[0, 173, 1], [0, 171, 7], [-1, 167, 10], [-2, 164, 10], [-4, 161, 9]])
REAR = card([[0, 171, -5], [0, 164, -11], [0, 153, -12], [0, 136, -14],
             [1, 121, -16], [1, 105, -18]], 'triangle')


class HairDeckTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'.build').mkdir(exist_ok=True)
        folder = tempfile.TemporaryDirectory(prefix='deck-check-', dir=ROOT/'.build')
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root/'cards.json'
        self.source.write_text(json.dumps([FRONT, REAR]), encoding='utf8')
        self.deck = read_cards(self.source)

    def test_non_square_ignore_mask_stays_aligned(self):
        from hairdeck_fit import project_mask
        for w,h in [(400,800),(800,400)]:
            mask = np.zeros((h,w),bool)
            mask[:50,:50] = True
            projected = project_mask(mask,w,h,192)
            y,x = np.where(projected)
            self.assertEqual((x.min(),y.min()), (48 if w<h else 0, 48 if h<w else 0))
            with self.assertRaises(ValueError):
                project_mask(mask,h,w,192)

    def test_loop_pairs_are_distinct_and_do_not_invent_ties(self):
        from hairdeck_groups import analyze_deck
        from hairdeck_library import load_template_deck
        for name,count in [('short-bob',0),('long-loose',0),('high-ponytail',1)]:
            deck,_ = load_template_deck(name)
            self.assertEqual(len(analyze_deck(deck)['tie_points']),count)
        deck = read_cards(ROOT/'characters/hair-engine-holdout-new/v1/assets/anime-hairdeck/cards.json')
        first = analyze_deck(deck)
        self.assertEqual([t['kind'] for t in first['tie_points']],['tail_left','tail_right'])
        self.assertGreaterEqual(first['summary']['regions']['bun'],2)
        self.source.write_text(json.dumps(json.loads(deck.raw)[::-1]),encoding='utf8')
        self.assertEqual(analyze_deck(read_cards(self.source))['tie_points'],first['tie_points'])

    def test_head_relative_collision_regions(self):
        from check_hair_collision import hair_regions
        glb = ROOT/'results/van-tuoc-r4/v1/character.glb'
        doc,acc = decode(glb)
        prim = next(m for m in doc['meshes'] if m['name']==PIECE)['primitives'][0]
        verts,idx = acc(prim['attributes']['POSITION']),acc(prim['indices']).reshape(-1,3)
        uv = acc(prim['attributes']['TEXCOORD_2'])
        body,face,info = hair_regions(doc,acc,verts,idx,uv)
        self.assertGreater(len(body),0)
        self.assertGreater(len(face),0)
        self.assertGreater(info['neck_length_m'],0)
        self.assertTrue((uv[face,1]>=-.5).all())

    def test_screening_does_not_claim_render_approval(self):
        from hairdeck_fit import auto_fit_hair
        image = ROOT/'characters/hair-samples/twintails/portrait.png'
        r = auto_fit_hair(self.deck,image,budget={'max_rounds':0})
        self.assertEqual(r['status'],'screening_only')
        self.assertIsNone(r['trials'][0]['feasible'])
        self.assertFalse(r['trials'][0]['accepted'])
        self.assertNotIn('approve',r['next_action'])

    def test_invalid_sources(self):
        for value in ([], [FRONT]*193, [{}], [{'shape': 'flat', 'seq': FRONT['seq']}],
                      [dict(FRONT, colors=[[1.5, .2, .3]])], [dict(REAR, seq=[[0]*5]*4)],
                      [dict(REAR, seq=[[float('nan')]*8]*4)], [dict(FRONT, seq=[[0]*8]*4)]):
            self.source.write_text(json.dumps(value), encoding='utf8')
            with self.assertRaises(ValueError):
                read_cards(self.source)
        with self.assertRaises(ValueError):
            read_cards(self.root/'tokens_seed0.npy')

    def test_card_rings_and_normals(self):
        for kind, seq, _ in self.deck.cards:
            p, n, uv, f, s = section(seq, kind, {})
            np.testing.assert_allclose(np.linalg.norm(n, axis=-1), 1.)
            self.assertEqual((s[0], s[-1]), (0., 1.))
            self.assertTrue(np.all(np.diff(uv[:, :, 1], axis=0) > 0))
            self.assertEqual(len(f), len(p)*16-4)
            edges = np.sort(np.stack([f, np.roll(f, 1, axis=1)], -1).reshape(-1, 2), axis=1)
            self.assertTrue((np.unique(edges, axis=0, return_counts=True)[1] == 2).all())
            a, b, c = p.reshape(-1, 3)[f].transpose(1, 0, 2)
            self.assertGreater(np.sum(a*np.cross(b, c)), 0.)
            fn = np.cross(b - a, c - a)
            area = np.linalg.norm(fn, axis=1)
            self.assertTrue((area > 1.e-10).all())
            vn = n.reshape(-1, 3)[f].mean(axis=1)
            self.assertTrue((np.einsum('ij,ij->i', fn, vn) > 0.).all())

    def test_sharp_bend_and_cap_normals_do_not_invert(self):
        # Wide ribbon making a tight 70-degree ponytail bend must neither fold nor invert cap normals.
        bend = card([[0, 171, -6], [0, 174, -8], [0, 176.2, -9.2], [0, 175.8, -10.5], [0, 173, -11.5], [0, 168, -12]], 'square')
        for row in bend['seq']:
            row[3] = 0.044
            row[4] = 0.018
        p, n, _, f, _ = section(np.array(bend['seq']), 'square', {})
        p_flat, n_flat = p.reshape(-1, 3), n.reshape(-1, 3)
        a, b, c = p_flat[f].transpose(1, 0, 2)
        fn = np.cross(b - a, c - a)
        self.assertTrue(np.isfinite(p).all() and np.isfinite(n).all())
        self.assertTrue((np.linalg.norm(fn, axis=1) > 1.e-10).all())
        self.assertGreater(np.sum(a * np.cross(b, c)), 0.)
        dots = np.einsum('ij,ij->i', fn, n_flat[f].mean(axis=1))
        self.assertTrue((dots > 0.).all(), f'Inverted triangle normals: min dot={dots.min()}')

    def test_local_cut_does_not_move_crown(self):
        xyz = np.vstack([seq[:, :3] for _, seq, _ in self.deck.cards])
        plain = fit(xyz)
        tuned = fit(xyz, clearance=1., length=.8, spread=1.3)
        np.testing.assert_allclose(plain[[0, 5]], tuned[[0, 5]])
        self.assertGreater(tuned[3, 1], plain[3, 1])
        self.assertGreater(tuned[-1, 1], plain[-1, 1])
        self.assertGreater(tuned[-1, 0], plain[-1, 0])
        for cut in ({'length': 9}, {'sweep': .3}, {'recolor': .8}, {'clearance': float('nan')}):
            with self.assertRaises(ValueError):
                verify_cut({'hair': cut}, PIECE)

    def test_skin_uv_and_color(self):
        model = Part(PIECE)
        make(model, self.deck, dye='444466')
        path = self.root/(PIECE+'.glb')
        model.save(path)
        _, weights, joints = read(path)
        names = {NAMES[i] for i in joints[weights > 0]}
        self.assertEqual(names, {'Head', 'Mane', 'Ends'})
        doc, accessor = decode(path)
        attrs = doc['meshes'][0]['primitives'][0]['attributes']
        tint = accessor(attrs['COLOR_0'])
        self.assertGreater(tint[-1, 1], tint[0, 1]+.25)
        self.assertAlmostEqual(accessor(attrs['TEXCOORD_0'])[-1, 1], 1.)

    def test_fringe_is_independent_and_cheeks_follow_collar(self):
        kind, seq, _ = self.deck.cards[0]
        original = section(seq, kind, {})[0]
        narrow = section(seq, kind, {}, fringe_left=.75)[0]
        # Compare the centreline in cm. Symmetric ring sums have rounding noise at x=0.
        np.testing.assert_allclose(narrow.mean(axis=1), original.mean(axis=1), atol=1.e-12, rtol=0.)
        self.assertLess(np.ptp(narrow[-1, :, 0]), np.ptp(original[-1, :, 0]))
        kind, seq, _ = self.deck.cards[1]
        np.testing.assert_array_equal(section(seq, kind, {})[0],
                                      section(seq, kind, {}, fringe_left=.75, sidelocks=.65)[0])
        lock = card([[8, 159, 5], [8, 155, 6], [8, 149, 7], [8, 144, 9], [8, 137, 13]])
        self.source.write_text(json.dumps([lock]), encoding='utf8')
        model = Part(PIECE)
        make(model, read_cards(self.source), dye='333447')
        _, _, _, _, j, w, _ = model.surfaces['anime-hair'][-1]
        self.assertEqual({NAMES[i] for i in j[w>0]}, {'Head', 'Neck', 'Chest'})
        self.assertEqual(NAMES[j[-1, w[-1].argmax()]], 'Chest')

    def test_portable_locked_replay(self):
        spec = initial(describe('Anime hair'), None, 730)
        spec['outfit']['hair'] = PIECE
        cut, art = style(730, None)
        cut['hair'] = {'length': 1., 'spread': 1., 'clearance': 0.}
        original = self.root/'v1'
        meta = bake_assets(spec, cut, 730, art, ['face'], 730, original, {}, self.deck)
        validate(spec)
        cache = {}
        loaded = inherit(spec, original, meta, cache)
        fresh = deepcopy(spec)
        fresh.pop('design')
        bake_assets(fresh, cut, 730, art, ['face'], 730, self.root/'v2', cache, loaded)
        first = assemble(spec, original/'character.glb')
        second = assemble(fresh, self.root/'v2'/'character.glb')
        self.assertEqual(first, second)
        self.assertEqual((self.root/'v2'/'assets'/PIECE/'cards.json').read_bytes(), self.deck.raw)
        altered, settings, _ = local_change(spec, fresh, ['hair'], cut, art, ['face'],
                                             ['hair.length=0.85', 'hair_color=5267bc'], False)
        self.assertEqual(altered['proportions'], spec['proportions'])
        self.assertEqual(settings['hair']['recolor'], 1)
        bake_assets(altered, settings, 730, art, ['face'], 730, self.root/'v3', cache, loaded)
        self.assertNotEqual(altered['design']['assets']['hair']['rev'], spec['design']['assets']['hair']['rev'])
        with self.assertRaises(ValueError):
            local_change(spec, fresh, ['hair'], cut, art, ['hair'], ['hair.length=0.9'], False)
        (original/'assets'/PIECE/'cards.json').write_bytes(loaded.raw+b' ')
        with self.assertRaisesRegex(ValueError, 'Changed HairDeck'):
            inherit(spec, original, meta, {})

    def test_visible_pupils_first(self):
        self.assertIn(PIECE, catalog()['generators']['hair'])
        clear = {'visibility': {'0': {'warning': False}}, 'hair_iou': .59}
        hidden = {'visibility': {'0': {'warning': True}}, 'hair_iou': .96}
        self.assertGreater(rank(clear), rank(hidden))
        self.assertGreater(rank(dict(clear, hair_regions={'fringe': .8})), rank(clear))

    def test_hair_material_contract_and_roundtrip(self):
        self.assertIn('hair_materials', catalog())
        # Presets default to source mode and accept valid 0/1 bounds
        mat = resolve_hair_material({'preset': 'anime-silk', 'specularWidth': 0.0, 'transmission': 1.0})
        self.assertEqual(mat['version'], 1)
        self.assertEqual(mat['colorMode'], 'source')
        self.assertEqual(mat['specularWidth'], 0.0)
        # Gradient mode resolves 3 colors cleanly
        grad = resolve_hair_material({'preset': 'anime-silk', 'colorMode': 'gradient',
                                      'rootColor': '#171827', 'baseColor': '#292c43', 'tipColor': '#237e89'})
        self.assertEqual(grad['tipColor'], '#237e89')
        # Reject invalid values, unknown fields, unsupported version, and contradictory color requests
        for bad in (
            {'preset': 'unknown'},
            {'version': 2},
            {'version': True},
            {'colorMode': 'neon'},
            {'specularStrength': 1.5},
            {'specularStrength': float('nan')},
            {'rootColor': '#12345'},
            {'unknownField': 0.5},
            {'colorMode': 'source', 'tipColor': '#237e89'},
        ):
            with self.assertRaises(ValueError):
                resolve_hair_material(bad)
        with self.assertRaises(ValueError):
            resolve_hair_material({'colorMode': 'source'}, recolor=1)
        # Round-trip recipe -> GLB -> decoded extras + TEXCOORD_2/3 + hair_strand map
        spec = initial(describe('Anime hair'), None, 731)
        spec['outfit']['hair'] = PIECE
        spec['hair_material'] = grad
        cut, art = style(731, None)
        cut['hair'] = {'length': 1., 'spread': 1., 'clearance': 0.}
        out_dir = self.root / 'mat-v1'
        bake_assets(spec, cut, 731, art, ['face'], 731, out_dir, {}, self.deck)
        validate(spec)
        glb_path = out_dir / 'character.glb'
        assemble(spec, glb_path)
        doc, acc = decode(glb_path)
        aster = doc['scenes'][0]['extras']['aster']
        self.assertEqual(aster['hairMaterial']['preset'], 'anime-silk')
        self.assertEqual(aster['hairMaterial']['colorMode'], 'gradient')
        self.assertIn('hair_strand', aster['maps'])
        hair_mesh = next(m for m in doc['meshes'] if m['name'] == PIECE)
        attrs = hair_mesh['primitives'][0]['attributes']
        self.assertIn('TEXCOORD_2', attrs)
        self.assertIn('TEXCOORD_3', attrs)
        uv2 = acc(attrs['TEXCOORD_2'])
        self.assertTrue(np.isfinite(uv2).all())
        self.assertTrue((uv2[:, 0] >= 0.0).all() and (uv2[:, 0] <= 1.0).all())
        # Preset switch via local_change keeps face locked and respects hair lock
        switched, _, _ = local_change(spec, deepcopy(spec), ['hair'], cut, art, ['face'],
                                      ['hair_material.preset=anime-gloss'], False)
        self.assertEqual(switched['hair_material']['preset'], 'anime-gloss')
        self.assertEqual(switched['proportions'], spec['proportions'])
        with self.assertRaises(ValueError):
            local_change(spec, deepcopy(spec), ['hair'], cut, art, ['hair'],
                         ['hair_material.preset=anime-matte'], False)

    def test_phase2_groups_order_mirror_locks_and_validation(self):
        import random
        from hairdeck_groups import (
            analyze_deck, apply_region_controls, load_group_map,
            save_group_map, validate_group_map,
        )
        from hairdeck_source import Deck

        # Construct synthetic deck with fringe, left/right sidelocks, nape, and an ultra-short unknown fragment
        c_fringe = card([[0.5, 173, 2], [0.5, 171, 7.5], [0.0, 167, 10.2], [-0.5, 163, 10.0], [-1.0, 160, 9.5]])
        c_left = card([[-5.5, 170, 2], [-6.8, 164, 4.5], [-7.2, 158, 5.5], [-6.8, 152, 5.5]])
        c_right = card([[5.5, 170, 2], [6.8, 164, 4.5], [7.2, 158, 5.5], [6.8, 152, 5.5]])
        c_nape = card([[0.0, 168, -7], [0.0, 161, -10.5], [0.0, 154, -10.5], [0.0, 148, -9.5]], 'triangle')
        c_short = card([[0.0, 162, 0.0], [0.1, 162.3, 0.1], [0.2, 162.5, 0.1]])  # < 1.2 cm -> unknown
        p = self.root / 'p2-cards.json'
        p.write_text(json.dumps([c_fringe, c_left, c_right, c_nape, c_short]), encoding='utf8')
        deck = read_cards(p)
        gmap = analyze_deck(deck)
        by_reg = {c['region']: c for c in gmap['cards']}
        self.assertIn('fringe', by_reg)
        self.assertIn('sidelock_left', by_reg)
        self.assertIn('sidelock_right', by_reg)
        self.assertIn('nape', by_reg)
        self.assertIn('unknown', by_reg)

        # 1. Order invariance
        shuf = list(deck.cards)
        random.Random(99).shuffle(shuf)
        gmap2 = analyze_deck(Deck(shuf, deck.raw, dict(deck.origin)))
        m1 = {c['id']: (c['region'], c['role'], c['parent_id'], c['clump_id']) for c in gmap['cards']}
        m2 = {c['id']: (c['region'], c['role'], c['parent_id'], c['clump_id']) for c in gmap2['cards']}
        self.assertEqual(m1, m2)

        # 2. Mirror X flips sidelock_left <-> sidelock_right
        mirrored_cards = []
        for kind, seq, cols in deck.cards:
            s2 = seq.copy()
            s2[:, 0] = 2 * PROXY[0] - s2[:, 0]
            mirrored_cards.append((kind, s2, cols))
        g_mir = analyze_deck(Deck(mirrored_cards, deck.raw, dict(deck.origin)))
        regs_orig = [c['region'] for c in gmap['cards']]
        regs_mir = [c['region'] for c in g_mir['cards']]
        self.assertEqual(regs_orig[1], 'sidelock_left')
        self.assertEqual(regs_mir[1], 'sidelock_right')
        self.assertEqual(regs_orig[2], 'sidelock_right')
        self.assertEqual(regs_mir[2], 'sidelock_left')

        # 3. Head proportion scaling keeps classifications stable
        g_big = analyze_deck(deck, proportions={'Cranium': 0.5, 'FaceLength': 0.2})
        self.assertEqual([c['region'] for c in g_big['cards']], regs_orig)

        # 4. Save/reload + non-compounding absolute transform + unknown & lock protection
        gp = save_group_map(self.root / 'hair-groups.json', gmap)
        reloaded = load_group_map(gp, deck)
        controls = {'sidelock_left': {'curve': 0.6, 'lift': 1.0}}
        d_a = apply_region_controls(deck, reloaded, controls)
        d_b = apply_region_controls(deck, reloaded, controls)
        for (_, sa, _), (_, sb, _) in zip(d_a.cards, d_b.cards):
            np.testing.assert_allclose(sa, sb, atol=1e-12)
        # Left sidelock moved; right sidelock and unknown stayed byte-identical
        self.assertFalse(np.allclose(d_a.cards[1][1][:, :3], deck.cards[1][1][:, :3]))
        np.testing.assert_array_equal(d_a.cards[2][1], deck.cards[2][1])
        np.testing.assert_array_equal(d_a.cards[4][1], deck.cards[4][1])

        # Locked region does not move
        g_locked = analyze_deck(deck, locks=['sidelock_left'])
        d_lock = apply_region_controls(deck, g_locked, controls)
        np.testing.assert_array_equal(d_lock.cards[1][1], deck.cards[1][1])

        # 5. Hash mismatch, empty region, non-finite & cycle rejection
        bad_hash = deepcopy(reloaded)
        bad_hash['cards_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            validate_group_map(bad_hash, deck)
        with self.assertRaisesRegex(ValueError, 'empty'):
            apply_region_controls(deck, reloaded, {'tail_center': {'length': 0.9}})
        with self.assertRaisesRegex(ValueError, 'Non-finite'):
            apply_region_controls(deck, reloaded, {'fringe': {'lift': float('nan')}})
        bad_cycle = deepcopy(reloaded)
        bad_cycle['cards'][0]['parent_id'] = bad_cycle['cards'][1]['id']
        bad_cycle['cards'][1]['parent_id'] = bad_cycle['cards'][0]['id']
        with self.assertRaisesRegex(ValueError, 'Cycle'):
            validate_group_map(bad_cycle, deck)

    def test_phase3_hairline_clump_fairing_and_single_side_edit(self):
        from hairdeck_groups import analyze_deck, apply_region_controls
        from hairdeck_shape import apply_shape_controls, hairline_y
        from hairdeck_eval import audit_hair_glb, compare_identity

        # Hairline arch stays safely above forehead eye floor across all parting values
        az = np.linspace(-np.pi, np.pi, 181)
        for pnorm in (-0.7, 0.0, 0.7):
            for st in ('natural', 'soft_arch', 'swept'):
                ys = hairline_y(az, parting_norm=pnorm, forehead_height=-0.8, style=st)
                self.assertTrue(np.isfinite(ys).all())
                front_mask = np.cos(az) > 0.5
                self.assertTrue((ys[front_mask] >= 164.0).all())
                self.assertTrue((ys <= 172.01).all())

        # Needle-tip thin flat ribbon must produce 0 flipped normals
        needle = card([[0, 171, -6], [0, 166, -9], [0, 160, -10], [0, 152, -10.5], [0, 144, -10.5]], 'triangle')
        for r, w, h in zip(needle['seq'], [0.014, 0.018, 0.014, 0.008, 0.0005], [0.002, 0.002, 0.001, 0.0004, 0.0001]):
            r[3], r[4] = w, h
        p, n, _, f, _ = section(np.array(needle['seq']), 'triangle', {})
        pf, nf = p.reshape(-1, 3), n.reshape(-1, 3)
        a, b, c = pf[f].transpose(1, 0, 2)
        fn = np.cross(b - a, c - a)
        fn_u = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        vn = nf[f].mean(axis=1)
        vn_u = vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
        self.assertTrue((np.einsum('ij,ij->i', fn_u, vn_u) > 0.0).all())

        # Single-side sidelock edit moves ONLY sidelock_left while keeping sidelock_right & non-hair GLB meshes untouched
        c_l = card([[-6.0, 168, 2], [-7.2, 162, 5], [-7.5, 156, 6], [-7.0, 150, 5.5]])
        c_r = card([[6.0, 168, 2], [7.2, 162, 5], [7.5, 156, 6], [7.0, 150, 5.5]])
        c_f = card([[0.0, 173, 2], [0.0, 171, 8], [0.0, 167, 10.2], [0.0, 163, 9.8]])
        fp = self.root / 'p3-side.json'
        fp.write_text(json.dumps([c_l, c_r, c_f]), encoding='utf8')
        d_src = read_cards(fp)
        gm = analyze_deck(d_src, locks=['sidelock_right'])
        d_edit = apply_region_controls(d_src, gm, {'sidelock_left': {'curve': 0.8, 'side_shift': 1.2}})
        d_shaped = apply_shape_controls(d_edit, gm, {'version': 1, 'hairline': {'style': 'natural'}, 'smooth': {'strength': 0.3}})
        self.assertFalse(np.allclose(d_shaped.cards[0][1][:, :3], d_src.cards[0][1][:, :3]))
        np.testing.assert_array_equal(d_shaped.cards[1][1], d_src.cards[1][1])

        # Verify non-hair meshes, morphs, rig & animations remain byte-identical across Phase 3 hair edits
        spec_a = initial(describe('Anime hair'), None, 732)
        spec_a['outfit']['hair'] = PIECE
        cut, art = style(732, None)
        cut['hair'] = {'length': 1.0, 'spread': 1.0, 'clearance': 0.0}
        dir_a = self.root / 'p3-a'
        bake_assets(spec_a, cut, 732, art, ['face'], 732, dir_a, {}, d_src)
        assemble(spec_a, dir_a / 'character.glb')

        spec_b = deepcopy(spec_a)
        spec_b.pop('design')
        spec_b['hair_controls'] = {'version': 1, 'hairline': {'style': 'natural'}, 'clump': {'sidelock_curve': 0.4, 'seed': 732}, 'smooth': 0.3}
        dir_b = self.root / 'p3-b'
        bake_assets(spec_b, cut, 732, art, ['face'], 732, dir_b, {}, d_src)
        assemble(spec_b, dir_b / 'character.glb')
        _, same = compare_identity(dir_b / 'character.glb', dir_a / 'character.glb')
        self.assertTrue(all(same.values()), f'Non-hair changed: {same}')
        audit = audit_hair_glb(dir_b / 'character.glb')
        self.assertEqual(audit['flipped_vn_vs_fn'], 0)

    def test_phase4_fit_edges_cache_isolation_and_hard_gates(self):
        from PIL import Image
        from hairdeck_fit import (
            analysis_cache_key, auto_fit_hair, cached_portrait_analysis,
            evaluate_masks, score_candidate,
        )

        # 1. Missing portrait / blank image without landmarks -> measurable=False (never uses Van Tuoc!)
        blank = self.root / 'blank.png'
        Image.new('RGB', (128, 128), (220, 220, 220)).save(blank)
        res_missing = auto_fit_hair(self.deck, self.root / 'nonexistent.png')
        self.assertFalse(res_missing['measurable'])
        res_blank = auto_fit_hair(self.deck, blank)
        self.assertFalse(res_blank['measurable'])

        # 2. Cache keys differ across different images, cameras, and masks (zero cross-character leakage)
        img_a = self.root / 'char_a.png'
        img_b = self.root / 'char_b.png'
        Image.new('RGB', (64, 64), (10, 20, 30)).save(img_a)
        Image.new('RGB', (64, 64), (90, 80, 70)).save(img_b)
        k_a = analysis_cache_key(img_a, camera_sig='cam0', mask_sha256='m1')
        k_b = analysis_cache_key(img_b, camera_sig='cam0', mask_sha256='m1')
        k_cam = analysis_cache_key(img_a, camera_sig='cam35', mask_sha256='m1')
        k_mask = analysis_cache_key(img_a, camera_sig='cam0', mask_sha256='m2')
        self.assertEqual(len({k_a, k_b, k_cam, k_mask}), 4)

        # 3. Mask evaluation: empty mask -> measurable=False; ignore_mask masks out accessory; flipped mirror changes left/right
        fake_analysis = {
            'normalizer_px': 40.0,
            'size': [128, 128],
            'points': [[64.0, 64.0, 1.0]] * 28,
        }
        empty = np.zeros((128, 128), dtype=bool)
        ev_empty = evaluate_masks(empty, empty, analysis=fake_analysis, ratio=1.0, offset=np.zeros(2))
        self.assertFalse(ev_empty['measurable'])

        ref = np.zeros((128, 128), dtype=bool)
        cand = np.zeros((128, 128), dtype=bool)
        ref[10:55, 20:108] = True   # crown + fringe + sides
        cand[10:55, 20:108] = True
        # Add an accessory protrusion on right side of ref only
        ref[15:40, 108:124] = True
        ev_raw = evaluate_masks(ref, cand, analysis=fake_analysis, ratio=1.0, offset=np.zeros(2))
        ign = np.zeros((128, 128), dtype=bool)
        ign[15:40, 108:124] = True
        ev_ign = evaluate_masks(ref, cand, analysis=fake_analysis, ratio=1.0, offset=np.zeros(2), ignore_mask=ign)
        self.assertTrue(ev_raw['measurable'] and ev_ign['measurable'])
        self.assertGreater(ev_ign['iou'], ev_raw['iou'])
        self.assertEqual(ev_ign['iou'], 1.0)
        self.assertEqual(ev_ign['chamfer_head_w'], 0.0)

        # Flipped mask swaps left and right regions
        ref_l = np.zeros((128, 128), dtype=bool)
        ref_l[25:70, 10:28] = True  # left side only (x_n < -0.84)
        ev_l = evaluate_masks(ref_l, ref_l, analysis=fake_analysis, ratio=1.0, offset=np.zeros(2))
        ev_r = evaluate_masks(ref_l[:, ::-1], ref_l[:, ::-1], analysis=fake_analysis, ratio=1.0, offset=np.zeros(2))
        self.assertTrue(ev_l['regions']['left']['visible'])
        self.assertFalse(ev_l['regions']['right']['visible'])
        self.assertTrue(ev_r['regions']['right']['visible'])
        self.assertFalse(ev_r['regions']['left']['visible'])

        # 4. Hard gate rejects eye occlusion & flipped tris even with perfect IoU=1.0
        bad_eye = score_candidate(ev_ign, visibility={'0': {'warning': True, 'near_pupil_pct': 45.0}})
        bad_mesh = score_candidate(ev_ign, mesh_audit={'flipped_vn_vs_fn': 2, 'nan_pos': 0, 'nan_nrm': 0, 'bad_weights': 0})
        good_lower_iou = score_candidate(ev_raw, visibility={'0': {'warning': False, 'near_pupil_pct': 100.0}},
                                         mesh_audit={'flipped_vn_vs_fn': 0, 'nan_pos': 0, 'nan_nrm': 0, 'bad_weights': 0})
        self.assertFalse(bad_eye['feasible'])
        self.assertFalse(bad_mesh['feasible'])
        self.assertTrue(good_lower_iou['feasible'])
        self.assertGreater(good_lower_iou['score'], bad_eye['score'])

    def test_phase5_hair_library_contract_isolation_and_compose(self):
        from hairdeck_library import (
            compose_templates, list_templates, load_template_deck,
            recommend_template, resolve_hair_style, style_to_hair_controls,
        )

        # 1. Catalog exposes library, units, and excludes holdout/third-party assets
        cat = catalog()
        self.assertIn('hair_library', cat)
        tmps = list_templates()
        self.assertEqual(set(tmps), {'high-ponytail', 'short-bob', 'long-loose'})
        self.assertNotIn('twintails', tmps)
        self.assertNotIn('shorekeeper', tmps)

        # 2. Explicit 0.0 vs None (omitted) distinction
        st_default = resolve_hair_style({'template': 'high-ponytail', 'parting': None})
        st_zero = resolve_hair_style({'template': 'high-ponytail', 'parting': 0.0, 'flyaways': 0.0})
        self.assertEqual(st_default['parting'], 0.16)
        self.assertEqual(st_zero['parting'], 0.0)
        self.assertEqual(st_zero['flyaways'], 0.0)

        # 3. Recommendation never assigns ponytail to loose-hair or twintails
        rec_twin = recommend_template(text='Anime girl with twin tails and silver hair')
        self.assertIsNone(rec_twin['template'])
        self.assertIn('no_matching_template', rec_twin['reason'])
        rec_loose = recommend_template(text='Long loose dark hair')
        self.assertEqual(rec_loose['template'], 'long-loose')
        rec_bob = recommend_template(text='Short bob chestnut hair')
        self.assertEqual(rec_bob['template'], 'short-bob')

        # 4. Invalid inputs and missing templates rejected
        for bad in (
            {'template': 'nonexistent'},
            {'template': 'short-bob', 'version': 2},
            {'template': 'short-bob', 'parting': 1.5},
            {'template': 'short-bob', 'softness': -0.1},
            {'template': 'short-bob', 'hairline': 'zigzag'},
            {'template': 'short-bob', 'physics': 'rocket'},
            {'template': 'short-bob', 'bogus': 1},
        ):
            with self.assertRaises(ValueError):
                resolve_hair_style(bad)

        # 5. Saved character remains isolated even if library registry later bumps version
        deck_bob, _ = load_template_deck('short-bob')
        spec = initial(describe('Anime girl'), None, 735)
        spec['outfit']['hair'] = PIECE
        spec['hair_style'] = resolve_hair_style({'template': 'short-bob', 'parting': 0.0})
        spec['hair_controls'] = style_to_hair_controls(spec['hair_style'])
        cut, art = style(735, None)
        cut['hair'] = {'length': 1.0, 'spread': 1.0, 'clearance': 0.0}
        saved_dir = self.root / 'p5-saved'
        meta = bake_assets(spec, cut, 735, art, ['face'], 735, saved_dir, {}, deck_bob)
        validate(spec)
        # Re-inheriting reads the character's own saved cards.json, independent of library registry
        reloaded = inherit(spec, saved_dir, meta, {})
        self.assertEqual(reloaded.origin['cards_sha256'], deck_bob.origin['cards_sha256'])

        # 6. Hair_style edit via local_change respects --lock hair and updates hair_controls
        edited, _, _ = local_change(spec, deepcopy(spec), ['hair'], cut, art, ['face'],
                                    ['hair_style.parting=-0.25', 'hair_style.sidelockCurve=0.45'], False)
        self.assertEqual(edited['hair_style']['parting'], -0.25)
        self.assertEqual(edited['hair_controls']['clump']['sidelock_curve'], 0.45)
        with self.assertRaises(ValueError):
            local_change(spec, deepcopy(spec), ['hair'], cut, art, ['hair'],
                         ['hair_style.parting=0.2'], False)

        # 7. Safe fringe + back composition (short-bob front + high-ponytail back)
        spliced = compose_templates('short-bob', 'high-ponytail')
        self.assertEqual(spliced.origin['method'], 'library-composed')
        self.assertGreater(len(spliced.cards), 20)
        self.assertLessEqual(len(spliced.cards), 192)
        part_s = Part(PIECE)
        make(part_s, spliced, dye='443850')
        spliced_path = self.root / (PIECE + '.glb')
        part_s.save(spliced_path)
        read(spliced_path)

    def test_phase7_moller_triangle_intersection_cases(self):
        from check_hair_collision import intersect_meshes

        # Case 1: Edge-crossing intersection with ZERO vertices inside either triangle
        h_v = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 1.0, 0.0]])
        h_t = np.array([[0, 1, 2]])
        # Second triangle crosses perpendicularly through the interior of triangle 1
        b_v = np.array([[0.5, 0.3, -0.5], [0.5, 0.3, 0.5], [0.5, 0.8, 0.5]])
        b_t = np.array([[0, 1, 2]])
        hits_cross = intersect_meshes(h_v, h_t, b_v, b_t)
        self.assertEqual(len(hits_cross), 1)

        # Case 2: Tangent touch at a single boundary vertex/edge (strict interior overlap = 0)
        b_tan = np.array([[0.5, 1.0, 0.0], [0.5, 1.5, -0.5], [0.5, 1.5, 0.5]])
        hits_tan = intersect_meshes(h_v, h_t, b_tan, b_t)
        self.assertEqual(len(hits_tan), 0)

        # Case 3: Well-separated triangles
        b_far = np.array([[0.5, 0.3, 2.0], [0.5, 0.3, 3.0], [0.5, 0.8, 3.0]])
        hits_far = intersect_meshes(h_v, h_t, b_far, b_t)
        self.assertEqual(len(hits_far), 0)


if __name__ == '__main__':
    unittest.main()
