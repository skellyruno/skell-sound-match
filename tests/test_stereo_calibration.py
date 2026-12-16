import numpy as np
import pytest
from skell_sound_match.stereo_calibration import diagnose


def pair():
    rng=np.random.default_rng(17)
    m,s=rng.normal(0,.025,(2,80000))
    return np.c_[m+s,m-s],np.c_[m*.7+s*1.2,m*.7-s*1.2]


def test_recover_gains():
    a,b=pair(); r=diagnose(a,b,8000,max_gain_db=6)
    assert r['status']=='diagnostic_candidate'
    assert np.allclose(r['gain_db_mid_side'],20*np.log10([1/.7,1/1.2]),atol=1e-10)
    assert max(r['after_mae_db']) < 1e-10 and not r['approved']


def test_no_improvement():
    a,_=pair(); assert diagnose(a,a,8000)['status']=='retain_baseline'


def test_later_regression():
    a,b=pair(); b[48000:]=a[48000:]
    assert diagnose(a,b,8000)['status']=='retain_baseline'


def test_missing_side():
    a,b=pair(); b[:,1]=b[:,0]
    assert diagnose(a,b,8000)['status']=='insufficient_overlap'


@pytest.mark.parametrize('mode',['nan','mismatch','mono','clip','rate'])
def test_invalid(mode):
    a,b=pair(); rate=8000
    if mode=='nan': b[0,0]=np.nan
    if mode=='mismatch': b=b[:-1]
    if mode=='mono': b=b[:,:1]
    if mode=='clip': b[0,0]=1.1
    if mode=='rate': rate=0
    with pytest.raises(ValueError): diagnose(a,b,rate)


def test_peak_gate():
    a,b=pair(); a*=3; b*=3; b[0]=[.99,.99]
    r=diagnose(a,b,8000,max_gain_db=6)
    assert r['estimated_peak_dbtp'] > -1 and r['status']=='retain_baseline'
