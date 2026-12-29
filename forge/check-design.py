"""Run against project meshes. All generated input and output are local test fixtures."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
import numpy as np

from anime_assets import ROOT, bake_assets, inherit, verify_cut
from anime_input import describe, validate
from anime_options import initial, local_change, propose, style, tips, variation, restrict_reference, brief
from anime_run import safe_name
from anime_fit import fit, landmarks
from anime_vision import read_image
from three_glb import assemble
from three_session import catalog
from verify import decode


def change(base,groups,edits=(),seed=115):
    raw=variation(base,groups if not edits else [],seed)
    src=initial(raw,None,seed)
    return local_change(base,src,groups,*style(seed,None),base['design']['locks'],edits,not edits)


class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT/'.build').mkdir(exist_ok=True)
        cls.scratch=tempfile.TemporaryDirectory(prefix='design-check-',dir=ROOT/'.build')
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.folder=Path(cls.scratch.name)
        cls.source=initial(describe('Anime tóc tết bạc, áo vạt lệch, váy xòe, cầm pháp trượng'),None,114)
        cls.cut,cls.art=style(114,None)
        cls.art['tips']=tips(cls.source['dyes'])
        cls.source,cls.cut=propose(cls.source,cls.cut,['face','hair'],'text',1,114)
        cls.meta=bake_assets(cls.source,cls.cut,114,cls.art,['face','hair'],114,cls.folder/'v2',{})
        validate(cls.source)

    def test_catalog_and_translated_prompt(self):
        data=catalog()
        self.assertEqual(data['slots']['head'],['anime'])
        for key,labels in data['image_labels'].items():
            self.assertTrue(set(labels)<=set(data['slots'][key]))
        for key,items in data['terms'].items():
            self.assertTrue(set(items)<=set(data['slots'][key]))
        for v in data['slots'].values():
            for k in filter(bool,v):
                self.assertTrue((ROOT/'models'/(k+'.glb')).is_file(),k)
        self.assertIn('toc tet',data['terms']['hair']['anime-plait'])
        for text in ['Áo giao lĩnh hoa đào, không cầm kiếm', 'dễ thương, cằm nhọn, học ở trường',
                     'red hair and blue eyes, no sword or shield','không có vũ khí']:
            gear=describe(text)['outfit']
            self.assertEqual((gear['weapon'],gear['offhand']),('',''))
        self.assertEqual(self.source['outfit']['weapon'],'staff')
        self.assertEqual(describe('Mắt xanh ngọc, tóc đỏ rượu')['dyes'],{'iris':'1faf9f','hair':'8d2341'})

    def test_replay_is_binary_identical_and_portable(self):
        parent=deepcopy(self.source)
        cache={}
        inherit(parent,self.folder/'v2',self.meta,cache)
        spec,cut,art=change(parent,[])
        spec,cut=propose(spec,cut,list(parent['outfit']),'text',0,114)
        bake_assets(spec,cut,114,art,['face','hair','skirt'],114,self.folder/'v1',cache)
        artifact=self.folder/'v1'/'character.glb'
        replay=assemble(spec,artifact)
        original=assemble(parent,self.folder/'v2'/'character.glb')
        self.assertEqual(replay,original)
        self.assertEqual(sha256(artifact.read_bytes()).hexdigest(),original['sha256'])
        doc,read=decode(artifact)
        self.assertEqual(len(doc['skins']),1)
        self.assertEqual(len(doc['skins'][0]['joints']),80)
        self.assertTrue(all('uri' not in obj for obj in doc['images']+doc['buffers']))
        for m in doc['meshes']:
            for entry in m['primitives']:
                weights=read(entry['attributes']['WEIGHTS_0'])
                np.testing.assert_allclose(weights.sum(1),1.,atol=1e-5)
        for record in spec['design']['assets'].values():
            name=record['id']
            self.assertTrue(any((self.folder/'v1'/'assets'/name).glob(name+'.*')))

    def test_saved_bytes_cannot_be_substituted(self):
        folder=self.folder/'tamper'
        local=folder/'assets'/'anime-plait'
        local.mkdir(parents=True)
        original=self.folder/'v2'/'assets'/'anime-plait'
        for path in original.glob('anime-plait*'):
            (local/path.name).write_bytes(path.read_bytes())
        (local/'anime-plait.glb').write_bytes(b'broken')
        with self.assertRaisesRegex(ValueError,'Changed content'):
            inherit(self.source,folder,self.meta,{})

    def test_lock_and_regional_change(self):
        for key in ('eyes','jaw','face','nose','mouth','hair','fringe'):
            with self.assertRaisesRegex(ValueError,'locked'):
                change(self.source,[key])
        with self.assertRaisesRegex(ValueError,'stay inside'):
            change(self.source,['top'],['hair=anime-bob'])
        opened=deepcopy(self.source)
        opened['design']['locks'].remove('hair')
        spec,cut,art=change(opened,['hair'],['hair=anime-bob'])
        self.assertEqual(spec['outfit'],{**opened['outfit'],'hair':'anime-bob'})
        self.assertEqual(spec['proportions'],opened['proportions'])
        self.assertEqual((cut,art),(self.cut,self.art))
        spec,cut,art=change(opened,['top'],['top.bias=0.42'])
        self.assertEqual(cut,{**self.cut,'top':{**self.cut['top'],'bias':.42}})
        self.assertEqual(art,self.art)
        self.assertEqual(spec['identity_seed'],114)
        self.assertNotEqual(change(opened,['top'])[1]['top'],self.cut['top'])
        for key in ('body','colors','arms','boots'):
            self.assertNotEqual(change(opened,[key])[0],change(opened,[])[0])

    def test_portrait_does_not_overwrite_missing_data(self):
        info={'cues':{'frame':'portrait','colors':{'hair':'a0c0d0'},'hair':'anime-bob'}}
        source=initial(describe('anime'),None,55)
        restrict_reference(source,self.source,info,['hair'])
        self.assertEqual(source['dyes'],{**self.source['dyes'],'hair':'a0c0d0'})
        for key in ('weapon','outfit','body','skirt','jewels'):
            with self.assertRaises(ValueError):
                restrict_reference(source,self.source,info,[key])

    def test_boundary_validation(self):
        for key in ('con','aux','com9','bad/path','..','c:dir','name.','a'*49,'id\n'):
            with self.assertRaises(ValueError):
                safe_name(key)
        for field,value in [('art',{'iris':float('nan')}),('seed',True),('locks',['missing']),
                            ('assets',{}),('cut',{'top':{'bias':float('inf')}})]:
            spec=deepcopy(self.source)
            spec['design'][field]=value
            with self.assertRaises(ValueError):
                validate(spec)
        for attr,value in [('rev','../assets'),('id','../../fake')]:
            spec=deepcopy(self.source)
            spec['design']['assets']['top'][attr]=value
            with self.assertRaises(ValueError):
                validate(spec)
        for key,value in [('hair','#@Q0010'),('gold',None),('unknown','123456')]:
            spec=deepcopy(self.source)
            spec['dyes'][key]=value
            with self.assertRaises(ValueError):
                validate(spec)
        for k,v in [('Height',0),('Eyes',float('nan')),('Almond',-.5),('Frame',True)]:
            spec=deepcopy(self.source)
            spec['proportions'][k]=v
            with self.assertRaises(ValueError):
                validate(spec)
        for invalid in [{'jewels':{'side':0}},{'top':{'folds':6.5}},{'train':{'length':100}},{'face':{}}]:
            with self.assertRaises(ValueError):
                verify_cut(invalid)
        with self.assertRaises(ValueError):
            read_image(Path('//example.invalid/path/a.png'))

    def test_occluded_eye_never_claims_normalized_fit(self):
        points=np.column_stack((landmarks({},18.,0.,0.,.4)*1200+[240,200],np.ones(28)))
        points[11:17,2]=.01
        result=fit(points)
        self.assertIsNone(result['normalizer_px'])
        self.assertIsNone(result['nme'])
        self.assertEqual(result['outcome'],'missing view')

    def test_text_brief_has_no_empty_accessory_slash(self):
        spec=initial(describe('Người dẫn đường tóc ngắn, áo khoác bất đối xứng'),None,2026)
        signs=brief(self.folder/'brief-check',None,spec,'Người dẫn đường tóc ngắn',False)
        self.assertEqual(len(signs),3)
        self.assertNotIn(' / ',signs[2].split(':',1)[-1])
        self.assertIn('chưa chỉ định',signs[2])


if __name__=='__main__':
    unittest.main(verbosity=2)
