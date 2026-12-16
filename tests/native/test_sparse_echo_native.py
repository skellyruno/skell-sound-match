import hashlib
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
import pytest
from skell_sound_match.sparse_delay import fit, shifted
from skell_sound_match._shared_match.native_echo import NativeSparseEcho
from skell_sound_match._shared_match.native_stereo import NativeStereoFinish


@pytest.fixture(scope='session')
def native_library(tmp_path_factory):
    # A configured external library is optional, not a missing prerequisite.
    # CI and normal source checkouts build the exact pinned native sources.
    supplied=os.environ.get('SKELL_SPARSE_ECHO_LIBRARY')
    if supplied:
        return Path(supplied).resolve(strict=True)
    source=Path(__file__).resolve().parents[2]/'native/shared_match'
    build=tmp_path_factory.mktemp('shared-match-native')
    subprocess.run(['cmake','-S',str(source),'-B',str(build),'-DCMAKE_BUILD_TYPE=Release'],check=True,timeout=120)
    subprocess.run(['cmake','--build',str(build),'--config','Release'],check=True,timeout=120)
    suffix='.dll' if sys.platform=='win32' else '.dylib' if sys.platform=='darwin' else '.so'
    return (build/'bin'/('skell_match_native'+suffix)).resolve(strict=True)


def test_native_consumer(native_library):
    engine=NativeSparseEcho(native_library,sha256=hashlib.sha256(native_library.read_bytes()).hexdigest())
    rng=np.random.default_rng(3);x=(.06*rng.normal(size=(50000,2))).astype('float32');y=.8*x+.35*shifted(x[:,::-1],6000)
    recipe=fit(x[:30000],y[:30000],44100,max_taps=2)
    assert np.max(abs(recipe.render(x,44100,native=engine)-recipe.render(x,44100)))<2e-6
    with pytest.raises(ValueError):recipe.render(x,44100,native=object())


@pytest.mark.parametrize('rate',[32000,44100,48000,96000,192000])
def test_stereo_finish(native_library,rate):
    from scipy import signal
    engine=NativeStereoFinish(native_library,sha256=hashlib.sha256(native_library.read_bytes()).hexdigest())
    rng=np.random.default_rng(5);x=(.06*rng.normal(size=(4096,2))).astype('float32')
    m=x.mean(1);s=(x[:,0]-x[:,1])*.5
    lo=signal.sosfilt(signal.butter(1,1800,fs=rate,output='sos'),s).astype('float32');side=s*1.4+lo*(.7-1.4)
    y=np.column_stack((m+side,m-side))
    assert np.max(abs(engine.render(x,rate,low=.7,high=1.4)-y))<2e-6
    assert np.array_equal(engine.render(x,rate,low=1.,high=1.),x)
    with pytest.raises(ValueError):engine.render(x,rate,low=0.,high=1.)
