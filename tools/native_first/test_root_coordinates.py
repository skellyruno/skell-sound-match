import base64,copy,json,numpy as np
from root_coordinates import root_variants
from one_shot_pipeline import neutral,append_native

def test_groups():
 a=np.ones((3,12),dtype='float32')*.01;d=append_native(neutral(),a,2);before=copy.deepcopy(d);v=list(root_variants(d));assert len(v)==6 and d==before
 for label,q in v:
  assert q['chain'][1:]==d['chain'][1:] and q['globals']==d['globals']
  state=json.loads(q['chain'][0]['nativeMatchState']);b=np.frombuffer(base64.b64decode(state['recipe']['root']['coefficients_f32le']),dtype='<f4').reshape(3,6,2)
  assert np.array_equal(b[:,0],a.reshape(3,6,2)[:,0]);assert np.isfinite(b).all()
  assert state['recipe']['root']['taps']==3

def test_abstention():
 assert list(root_variants(neutral()))==[]
 assert list(root_variants(append_native(neutral(),[[1,1,1,-1]])))==[]
 d=append_native(neutral(),np.ones((2,6))*.01,1);d['chain'][0]['wet']=.5;assert list(root_variants(d))==[]
