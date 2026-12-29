"""Exercise the real anime GLB topology, portrait measurements and lock contract."""
import unittest

import numpy as np
from anime_assets import ROOT
from anime_contour import outline
from anime_features import FIELDS, FEATURES, ease_lids
from anime_fit import landmarks
from anime_input import describe, validate
from anime_options import initial, members, local_change, style
from three_face import sculpt
from three_skin import fit_mesh
from verify import decode


def area(points,indices):
    a,b,c=points[indices].transpose(1,0,2)
    return np.cross(b-a,c-a)


class PortraitTests(unittest.TestCase):
    def test_shape_limits_and_locks(self):
        self.assertTrue(set(FIELDS)<=members(['face']))
        for group,names in FEATURES.items():
            spec=describe()
            cut,art=style(42,None)
            spec['design']={'cut':cut,'art':art}
            for name in names:
                self.assertIn(name,members([group]))
                with self.assertRaises(ValueError):
                    local_change(spec,describe(),[group],cut,art,['face'],[name+'=.4'],False)
                other='nose' if group!='nose' else 'jaw'
                with self.assertRaises(ValueError):
                    local_change(spec,describe(),[other],cut,art,[],[name+'=.4'],False)
                updated,_,_=local_change(spec,describe(),[group],cut,art,[],[name+'=.4'],False)
                self.assertNotIn(name,spec['proportions'])
                self.assertEqual(updated['proportions'][name],.4)
                updated['proportions'][name]=1.001
                with self.assertRaisesRegex(ValueError,'Out of range'):
                    validate(updated)

    def test_unambiguous_face_and_eye_descriptions(self):
        a=describe('Mặt tròn, mắt hẹp, môi đầy, lông mày rậm')
        b=describe('Hàm vuông, mắt tròn, môi mỏng, sống mũi cao')
        for spec in (a,b):
            validate(initial(spec,None,72))
        x,y=a['proportions'],b['proportions']
        for key in ('Jaw','Eyes','IrisSize'):
            self.assertLess(x[key],y[key])
        self.assertGreater(x['LipVolume'],y['LipVolume'])
        self.assertGreater(x['BrowWeight'],0.)
        self.assertGreater(y['Bridge'],0.)

    def test_retry_preserves_unaffected_regions(self):
        before=describe('Anime, mắt hẹp, hàm vuông, môi đầy, sống mũi cao')['proportions']
        after=ease_lids(before)
        self.assertGreater(after['Eyes'],before['Eyes'])
        for key in before.keys()-members(['eyes']):
            self.assertEqual(before[key],after[key])

    def test_small_face_skips_outline(self):
        from PIL import Image
        with Image.open(ROOT/'models'/'anime-sdf.png') as source:
            pixels=np.array(source.convert('RGB'))
        points=np.column_stack((landmarks({})*200+[220,220],np.ones(28)))
        self.assertEqual(outline(pixels,points),{})

    def test_skin_lips_and_lashes_do_not_fold(self):
        doc,read=decode(ROOT/'models'/'anime.glb')
        model=doc['meshes'][0]
        keys=[*FIELDS,'Mouth','Eyes','Sockets','Bridge','Cheeks','Chin','Jaw','Taper','Spacing','Almond','EyeTilt','Brows']
        rng=np.random.default_rng(1301)
        spec=describe()
        for index in range(80):
            weights=rng.uniform(-1.,1.,len(keys)) if index<48 else rng.choice([-1.,1.],len(keys))
            profile={k:float(v) for k,v in zip(keys,weights)}
            profile['Almond']=abs(profile['Almond'])
            spec['proportions']=profile
            validate(spec)
            surface=None
            for item in model['primitives']:
                attrs={k:read(i) for k,i in item['attributes'].items()}
                original=attrs['POSITION']
                indices=read(item['indices']).reshape(-1,3)
                uv=attrs['TEXCOORD_0'].copy()
                layer=doc['materials'][item['material']]['name']
                channels={k:{n:read(v) for n,v in row.items()} for k,row in
                          zip(model['extras']['targetNames'],item['targets'],strict=True)}
                expressions=fit_mesh(spec,'anime',attrs,channels)
                surface=sculpt(attrs,original,layer,profile,indices.ravel(),surface)
                posed=attrs['POSITION']
                self.assertTrue(np.all((area(posed,indices)*area(original,indices)).sum(1)>0),(index,layer))
                np.testing.assert_array_equal(attrs['TEXCOORD_0'],uv)
                np.testing.assert_allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1.,atol=2e-5)
                if layer=='anime-eye':
                    for key in ('Blink','Joy'):
                        closed=(posed+expressions[key]).reshape(2,13,45,3)
                        self.assertLess(np.ptp(closed,axis=1).max(),1.e-6,(index,key))


if __name__=='__main__':
    unittest.main(verbosity=2)
