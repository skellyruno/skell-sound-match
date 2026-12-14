"""Preserve the historical envelope extractor's exact arithmetic."""
import math
import numpy as np
import pytest
from skell_sound_match.wav_only.vocal_knob_search import _features, Window

@pytest.mark.parametrize('sr',[32000,44100,48000,96000,192000])
@pytest.mark.parametrize('dtype',[np.float32,np.float64])
@pytest.mark.parametrize('length',['short','tenth','second'])
def test_envelope_parity(sr,dtype,length):
    n={'short':512,'tenth':sr//10,'second':sr+27}[length]
    x=np.random.default_rng(17).normal(0,.1,(n,2)).astype(dtype)
    mid=(x[:,0]+x[:,1])/2
    win=max(128,round(sr*.025));hop=max(64,round(sr*.010))
    old=np.asarray([math.sqrt(float(np.mean(mid[i:i+win]**2))+1e-14)
                    for i in range(0,len(mid)-win+1,hop)])
    assert np.array_equal(_features(x,sr,Window(0,n/sr))['env_db'],20*np.log10(old+1e-10))
