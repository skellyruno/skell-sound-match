import numpy as np,pytest,copy
from character_refine import transient_proposals,room_variants
from one_shot_pipeline import neutral
from pitch_evidence import pitch_room_start

def audio():
 x=np.random.default_rng(38).normal(0,.04,(88200,2));x[::1000]*=5;return x

def test_same_gain():
 x=audio();assert transient_proposals(x,x*.4,0)==[]

def test_transient_compression():
 x=audio();t=np.clip(x,-.1,.1);p=transient_proposals(x,t,0);assert p and all(-.7<=n['slope']<0 and n['weights']==[0.]*12 for _,n in p)

def test_transient_expansion():
 x=audio();t=x.copy();t[::1000]*=2;p=transient_proposals(x,t,0);assert p and all(0<n['slope']<=.5 for _,n in p)

def test_room_only_changes_room():
 d=pitch_room_start(neutral(),-12,0,.65);snap=copy.deepcopy(d);v=list(room_variants(d));assert len(v)==6 and d==snap
 for _,q in v:assert q['chain'][0]==d['chain'][0] and q['chain'][2:]==d['chain'][2:] and q['chain'][1]['slotId']==1
 assert list(room_variants(neutral()))==[]
@pytest.mark.parametrize('bad',['nan','shape','complex','silent','gain'])
def test_invalid(bad):
 x=audio();y=x.copy();g=0
 if bad=='nan':y[0,0]=np.nan
 if bad=='shape':y=y[:,0]
 if bad=='complex':y=y.astype(complex)
 if bad=='silent':y[:]=0
 if bad=='gain':g=25
 with pytest.raises(ValueError):transient_proposals(x,y,g)
