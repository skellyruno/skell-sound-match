import numpy as np
import pytest
import hashlib
from unified_search import RootEvidence,Tournament,search,refine,neutral,encode,decode
from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window

@pytest.fixture
def audio():
    rng=np.random.default_rng(10);t=np.arange(88200)/44100
    x=(.05*np.sin(2*np.pi*220*t)+.015*rng.normal(size=len(t)))*np.repeat(np.linspace(.2,1,20),4410)
    return np.column_stack((x,.8*x)).astype('float32')

def test_shared_fft(audio):
    ev=RootEvidence(audio);opts=[(1025,.006,.2),(1025,.015,.2)];one=list(ev.fit(audio,2,opts));assert ev.fft_count==2
    for (n,r,w,z) in one:
        other=RootEvidence(audio);q=list(other.fit(audio,2,[(n,r,w)]))[0][-1];assert np.array_equal(q,z)
    assert len(one)==2;list(ev.fit(audio,4,[(1025,.006,.2)]));assert ev.fft_hits==1 and ev.fft_count==3
    assert all(np.isfinite(z).all() and z.shape==(1025,12) for _,_,_,z in one)

def test_exact_cached_features(audio):
    y=audio*.7+np.roll(audio,20,axis=0)*.1
    pool=Tournament(audio,lambda raw:y,_features,_score,Window,8)
    q=pool.offer('root',encode(neutral()),'A')
    assert q.metrics=={k:_score(_features(audio,44100,Window(a/44100,b/44100)),_features(y,44100,Window(a/44100,b/44100))) for k,(a,b) in pool.windows.items()}
    assert pool.offer('duplicate',q.raw,'A') is None and pool.hits==1 and pool.calls==1

def test_two_lineages_and_monotonic_champion(audio):
    def render(raw):
        gain=decode(raw)['globals']['outputDb'];return audio*10**(gain/20)
    pool=Tournament(audio,render,_features,_score,Window,8)
    vals=[]
    for g,lineage in ((5.,'A'),(4.,'B'),(.1,'A'),(.2,'A'),(7.,'C'),(0.,'B')):
        d=neutral();d['globals']['outputDb']=g;pool.offer(str(g),encode(d),lineage);vals.append(pool.survivors[0].rank)
        if len(pool.survivors)>1:assert len({q.lineage for q in pool.survivors})==2
    assert vals==sorted(vals,reverse=True)
    raw,r=pool.finish();assert hashlib.sha256(raw).hexdigest()==r['selected_sha256'];assert pool.calls<=8 and not r['promotion']

def test_budget_reserves_final(audio):
    pool=Tournament(audio,lambda raw:audio,_features,_score,Window,8)
    for i in range(12):
        d=neutral();d['globals']['outputDb']=i*.1;pool.offer(str(i),encode(d),'A')
    assert pool.calls==7
    raw,r=pool.finish();assert pool.calls==8

@pytest.mark.parametrize('bad',['nan','silent','short','complex','shape'])
def test_bad_target(audio,bad):
    x=audio.copy()
    if bad=='nan':x[0,0]=np.nan
    if bad=='silent':x[:]=0
    if bad=='short':x=x[:100]
    if bad=='complex':x=x.astype(complex)
    if bad=='shape':x=x[:,0]
    with pytest.raises(ValueError):Tournament(x,lambda raw:audio,_features,_score,Window,8)

def test_bad_render(audio):
    pool=Tournament(audio,lambda raw:audio[:1],_features,_score,Window,8)
    with pytest.raises(ValueError):pool.offer('bad',encode(neutral()),'A')

def test_shared_impulse_preserves_taper(audio, monkeypatch):
    options = [(513, .01, .2), (1025, .01, .2), (769, .01, .2)]
    expected = [next(RootEvidence(audio).fit(audio, 4, [o]))[-1] for o in options]
    calls = []
    original = np.linalg.solve
    def count(*args):
        calls.append(1)
        return original(*args)
    monkeypatch.setattr(np.linalg, "solve", count)
    results = list(RootEvidence(audio).fit(audio, 4, options))
    assert len(calls) == 1
    for actual, ref in zip(results, expected):
        np.testing.assert_array_equal(actual[-1], ref)
