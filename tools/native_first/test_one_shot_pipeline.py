import json
import numpy as np
import pytest
import one_shot_pipeline as p

@pytest.fixture
def audio():
 t=np.arange(88200)/44100;v=.09*np.sin(2*np.pi*220*t);return np.column_stack((v,v)).astype('float32')

def test_native_builder():
 a=p.neutral(False);z=p.append_native(a,[[1,1,1,-1]])
 assert a['chain'][0]['enabled'] is False and z['chain'][0]['enabled'] is True and z['chain'][0]['type']==59
 assert p.decode(p.encode(z))==z
 with pytest.raises(ValueError):p.append_native(a,np.zeros((1,12)),kind=0)

def test_search_contract(audio,monkeypatch):
 # A mock callback tests the orchestration and package identity, not native DSP.
 def coeff(x,t,k,n,r,w):
  z=np.zeros((129,{0:4,3:6,4:12,2:12}[k]));z[128,:2]=1;return z
 monkeypatch.setattr(p,'balanced_fit',coeff);monkeypatch.setattr(p,'broad_eq',lambda *a:np.array([[1,1,1,-1]]));monkeypatch.setattr(p,'propose_band',lambda *a:[[0.]*6]*4);monkeypatch.setattr(p,'fit_window_curve',lambda *a:([-110,-80,-60,-45,-34,-24,-12,0],[0.]*8))
 seen=[]
 def render(raw):
  d=p.decode(raw);seen.append(raw);return audio*10**(d['globals']['outputDb']/20)
 metric=lambda t,y:{'score':float(np.mean(abs(t-y)))}
 raw,r=p.search(audio,render,metric)
 assert p.hashlib.sha256(raw).hexdigest()==r['selected_sha256'] and raw==seen[-1]
 assert not r['promotion'] and not r['independent'] and len(r['rows'])<=15
 assert all(p.decode(x)['globals']['inputDb']==0 for x in seen)
 assert sum(not any(s['enabled'] for s in p.decode(x)['chain']) for x in seen)==2
 assert len(seen)<=18
 assert p.decode(raw)['chain'][0]['enabled']

def test_reject_invalid(audio):
 with pytest.raises(ValueError):p.search(audio[:10],lambda r:audio,lambda *a:{'score':0})
 with pytest.raises(ValueError):p.search(audio,lambda r:np.zeros((1,2)),lambda *a:{'score':0})
