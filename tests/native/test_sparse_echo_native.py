import hashlib
import os
from pathlib import Path
import numpy as np
import pytest
from skell_sound_match.sparse_delay import fit, shifted
from skell_sound_match._shared_match.native_echo import NativeSparseEcho


def test_native_consumer():
    p=Path(os.environ['SKELL_SPARSE_ECHO_LIBRARY']);engine=NativeSparseEcho(p,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    rng=np.random.default_rng(3);x=(.06*rng.normal(size=(50000,2))).astype('float32');y=.8*x+.35*shifted(x[:,::-1],6000)
    recipe=fit(x[:30000],y[:30000],44100,max_taps=2)
    assert np.max(abs(recipe.render(x,44100,native=engine)-recipe.render(x,44100)))<2e-6
    with pytest.raises(ValueError):recipe.render(x,44100,native=object())
