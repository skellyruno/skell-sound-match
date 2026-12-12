import copy
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import patch

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import score_native_packages as native


# Explicit subprocess stand-in for protocol tests ONLY. It is not Skell DSP.
FAKE = '''#!/usr/bin/env python3
import sys, json, zipfile
import soundfile as sf
from pathlib import Path
mode,preset,dry,out,tail,bpm=sys.argv[1:]
assert mode=='--preview-preset' and tail=='0'
with zipfile.ZipFile(preset) as z: p=json.loads(z.read('preset.json'))
x,sr=sf.read(dry,always_2d=True,dtype='float32')
if p['name']=='crash': sys.exit(9)
if p['name']=='bad-geometry': x=x[:-1]
if p['name']=='unsafe': x*=10
elif p['name']=='close': x*=.5
else: x*=.8
sf.write(out,x,sr,subtype='FLOAT')
print(f'Preview: test stand-in | rate {sr} | removed latency 20 samples | frames {len(x)}')
'''


def features(x,sr,w):
    return float(np.sqrt(np.mean(x[round(w[0]*sr):round(w[1]*sr)]**2)))


def score(ref,candidate):
    return {'score':abs(ref-candidate)}


def peak(x):
    return 20*np.log10(max(1e-12,float(np.max(np.abs(resample_poly(x,4,1,axis=0))))))


class NativeCampaign(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.renderer=self.root/'stand-in';self.renderer.write_text(FAKE);self.renderer.chmod(0o700)
        sr=44100; t=np.arange(sr*2)/sr
        x=np.column_stack((.2*np.sin(2*np.pi*440*t),.1*np.cos(2*np.pi*440*t))).astype('float32')
        self.dry=self.root/'dry.wav';self.ref=self.root/'ref.wav'
        sf.write(self.dry,x,sr,subtype='FLOAT');sf.write(self.ref,x*.5,sr,subtype='FLOAT')
        self.manifest=dict(schema='skell.native-package-campaign.v1',preset_revision='1'*40,core_revision='2'*40,
            renderer=str(self.renderer),renderer_sha256=native.digest(self.renderer),dry=str(self.dry),dry_sha256=native.digest(self.dry),
            target=str(self.ref),target_sha256=native.digest(self.ref),same_take=True,take_id='synthetic',target_stage='main',baseline_sha256=None,
            windows={'train':[0,.5],'development':[.6,1.1],'late':[1.2,1.9]},candidates=[])
        for n in ('close','far','unsafe','crash','bad-geometry'):
            p=self.root/(n+'.skellpreset')
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('preset.json',json.dumps({'schemaVersion':2,'name':n,'chain':[{'slotId':i,'type':0} for i in range(16)]}))
            self.manifest['candidates'].append({'path':str(p),'sha256':native.digest(p)})
        self.output=self.root/'result'

    def run_campaign(self,m=None):
        return native.run(self.manifest if m is None else m,self.output,features=features,score=score,peak=peak)

    def test_selects_exact_bytes_and_rejects_failure_and_stress(self):
        r=self.run_campaign()
        self.assertEqual(r['selected_sha256'],self.manifest['candidates'][0]['sha256'])
        self.assertEqual(native.digest(self.output/'winner.skellpreset'),r['selected_sha256'])
        self.assertEqual([x['status'] for x in r['candidates']],['safe_research','safe_research','rejected','rejected','rejected'])
        self.assertFalse(r['production_approved']);self.assertFalse(r['independent_validation'])
        self.assertEqual(r['selected_late']['score'],0.)

    def test_existing_native_baseline_wins(self):
        self.manifest['baseline_sha256']=self.manifest['candidates'][0]['sha256']
        r=self.run_campaign()
        self.assertEqual(r['status'],'retained_baseline')
        self.assertIn('baseline_late',r)
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_existing_native_baseline_improved(self):
        self.manifest['baseline_sha256']=self.manifest['candidates'][1]['sha256']
        r=self.run_campaign()
        self.assertEqual(r['status'],'research_candidate_only')
        self.assertEqual(r['selected_sha256'],self.manifest['candidates'][0]['sha256'])

    def test_stereo_guard_vetoes_scalar_improvement(self):
        self.renderer.write_text(FAKE.replace("elif p['name']=='close': x*=.5",
            "elif p['name']=='close': x*=.5; x[:,1]*=-1"))
        # In-phase stereo target makes the polarity regression unambiguous.
        x, sr = sf.read(self.dry, dtype='float32')
        x[:,1] = x[:,0]
        sf.write(self.dry,x,sr,subtype='FLOAT')
        sf.write(self.ref,x*.5,sr,subtype='FLOAT')
        self.manifest.update(renderer_sha256=native.digest(self.renderer),
            dry_sha256=native.digest(self.dry),target_sha256=native.digest(self.ref),
            baseline_sha256=self.manifest['candidates'][1]['sha256'],stereo_guard=True)
        self.manifest['candidates'] = self.manifest['candidates'][:2]
        r=self.run_campaign()
        self.assertEqual(r['status'],'retained_baseline')
        self.assertFalse(r['candidates'][0]['stereo_guard']['development']['passes'])
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_stereo_guard_allows_gain_only_improvement(self):
        self.manifest.update(baseline_sha256=self.manifest['candidates'][1]['sha256'],stereo_guard=True)
        self.manifest['candidates'] = self.manifest['candidates'][:2]
        r=self.run_campaign()
        self.assertEqual(r['status'],'research_candidate_only')
        self.assertTrue(r['selected_late_stereo_guard']['passes'])

    def test_unverified_baseline_protects_winner(self):
        self.manifest['baseline_sha256']=self.manifest['candidates'][3]['sha256']
        r=self.run_campaign()
        self.assertEqual(r['status'],'baseline_not_verified')
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_missing_baseline_declaration(self):
        self.manifest.pop('baseline_sha256')
        with self.assertRaises(ValueError):self.run_campaign()

    def test_late_veto_does_not_select_another(self):
        self.manifest['baseline_sha256']=self.manifest['candidates'][1]['sha256']
        def late_features(x,sr,w):
            v=features(x,sr,w)
            return v if w[0] != 1.2 else 0.
        r=native.run(self.manifest,self.output,features=late_features,score=score,peak=peak)
        self.assertEqual(r['status'],'late_veto')
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_component_gate(self):
        self.assertFalse(native.improves({'score':.5,'crest_error_db':2},{'score':.8,'crest_error_db':1}))
        self.assertFalse(native.improves({'score':.5,'gain_to_match_db':-.8},{'score':.8,'gain_to_match_db':.1}))
        self.assertTrue(native.improves({'score':.5,'crest_error_db':1.05},{'score':.8,'crest_error_db':1}))

    def test_excessive_latency_rejected_without_winner(self):
        self.renderer.write_text(FAKE.replace('latency 20 samples', 'latency 133 samples'))
        self.manifest['renderer_sha256'] = native.digest(self.renderer)
        self.manifest['candidates'] = self.manifest['candidates'][:1]
        self.manifest['baseline_sha256'] = self.manifest['candidates'][0]['sha256']
        r = self.run_campaign()
        self.assertEqual(r['status'], 'baseline_not_verified')
        self.assertIn('below 3 ms', r['candidates'][0]['reason'])
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_wrong_renderer_hash(self):
        self.manifest['renderer_sha256']='0'*64
        with self.assertRaises(ValueError):self.run_campaign()
        self.assertFalse(self.output.exists())

    def test_wrong_preset_hash(self):
        self.manifest['candidates'][0]['sha256']='0'*64
        with self.assertRaises(ValueError):self.run_campaign()

    def test_no_fallback_or_winner_on_failure(self):
        self.manifest['candidates']=self.manifest['candidates'][2:]
        r=self.run_campaign()
        self.assertEqual(r['status'],'no_safe_candidate')
        self.assertFalse((self.output/'winner.skellpreset').exists())

    def test_existing_output_protected(self):
        self.output.mkdir();(self.output/'sentinel').write_text('keep')
        with self.assertRaises(FileExistsError):self.run_campaign()
        self.assertEqual((self.output/'sentinel').read_text(),'keep')

    def test_pair_and_window_validation(self):
        self.manifest['same_take']=False
        with self.assertRaises(ValueError):self.run_campaign()
        self.manifest['same_take']=True;self.manifest['windows']['late']=[.7,1.8]
        with self.assertRaises(ValueError):self.run_campaign()

    def test_late_only_evaluated_for_selected(self):
        calls=[]
        def trace(x,sr,w):
            calls.append(tuple(w));return features(x,sr,w)
        native.run(self.manifest,self.output,features=trace,score=score,peak=peak)
        self.assertEqual(calls.count((1.2,1.9)),2)


if __name__=='__main__':unittest.main()
