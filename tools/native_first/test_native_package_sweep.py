import base64
import copy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import soundfile as sf
import native_package_sweep as sweep
from prepare_native_campaign import bind


class PackageSweep(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.doc = dict(schemaVersion=2, name='Protected', globals=dict(inputDb=0, outputDb=0),
                        chain=[dict(slotId=i, type=0, enabled=False, wet=1, params=[.5]*16) for i in range(16)])
        self.doc['chain'][0].update(type=2, enabled=True)
        self.doc['chain'][1].update(type=18, enabled=True)
        self.raw = sweep.encode(self.doc)
        self.bank = self.root/'bank.json'
        self.bank.write_text(json.dumps(dict(generation=121, entries=[dict(id='test', title='Protected', sha256=sweep.sha(self.raw), payload=base64.b64encode(self.raw).decode())])))

    def test_real_package_variants_keep_identity_and_baseline(self):
        variants = sweep.variants(self.raw)
        self.assertEqual(variants[0], ('baseline', self.raw))
        self.assertGreater(len(variants), 10)
        self.assertEqual(variants, sweep.variants(self.raw))
        self.assertEqual(len(variants), len({sweep.sha(r) for _,r in variants}))
        for _, raw in variants:
            d = sweep.decode(raw)
            self.assertEqual(d['name'], self.doc['name'])
            for i,s in enumerate(d['chain']):
                self.assertEqual((s['slotId'],s['type'],s['enabled']), (i,self.doc['chain'][i]['type'],self.doc['chain'][i]['enabled']))
                if not s['enabled']:
                    self.assertEqual(s,self.doc['chain'][i])
                self.assertTrue(all(0<=p<=1 for p in s['params']))

    def test_hosted_and_native_fl_rejected(self):
        for kind in (12,58):
            d = copy.deepcopy(self.doc);d['chain'][9]['type']=kind
            with self.assertRaises(ValueError): sweep.variants(sweep.encode(d))
        d=copy.deepcopy(self.doc);d['chain'][9]['hostState']='state'
        with self.assertRaises(ValueError): sweep.variants(sweep.encode(d))

    def test_bank_hash_and_immutable_output(self):
        old = self.bank.read_bytes(); out = self.root/'out'
        ledger=sweep.stage(self.bank,out)
        self.assertEqual(self.bank.read_bytes(),old)
        self.assertEqual((out/ledger['targets'][0]['candidates'][0]['path']).read_bytes(),self.raw)
        with self.assertRaises(FileExistsError): sweep.stage(self.bank,out)
        d=json.loads(old);d['entries'][0]['sha256']='0'*64;self.bank.write_text(json.dumps(d))
        with self.assertRaises(ValueError): sweep.stage(self.bank,self.root/'bad')
        self.assertFalse((self.root/'bad').exists())

    def test_bind_pins_actual_bytes_and_pair_identity(self):
        out=self.root/'out';ledger=sweep.stage(self.bank,out)
        x=np.ones((44100,2),dtype='float32')*.1
        dry=self.root/'dry.wav';ref=self.root/'ref.wav';sf.write(dry,x,44100,subtype='FLOAT');sf.write(ref,x*.5,44100,subtype='FLOAT')
        renderer=self.root/'synthetic-build-identity-only';renderer.write_bytes(b'test only')
        pair=dict(entry_id='test',same_take=True,take_id='test',target_stage='main',dry=str(dry),dry_sha256=sweep.sha(dry.read_bytes()),target=str(ref),target_sha256=sweep.sha(ref.read_bytes()),windows=dict(train=[0,.3],development=[.33,.63],late=[.66,1.]))
        build=dict(schema='skell.native-preview-build.v1',target='SkellPresetAlchemistRender',preset_revision='1'*40,core_revision='2'*40,renderer=str(renderer),renderer_sha256=sweep.sha(renderer.read_bytes()))
        m=bind(out,'test',pair,build)
        self.assertEqual(m['baseline_sha256'],sweep.sha(self.raw))
        self.assertEqual(len(m['candidates']),len(ledger['targets'][0]['candidates']))
        with self.assertRaises(ValueError): bind(out,'test',{**pair,'entry_id':'wrong'},build)
        with self.assertRaises(ValueError): bind(out,'test',pair,{**build,'renderer_sha256':'0'*64})
        (out/ledger['targets'][0]['candidates'][1]['path']).write_bytes(b'tamper')
        with self.assertRaises(ValueError): bind(out,'test',pair,build)


if __name__=='__main__': unittest.main()
