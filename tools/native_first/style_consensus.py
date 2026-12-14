"""Common distribution-only corrections for different vocal performances."""
import numpy as np
from scaled_native_fit import style_curve
from spectral_balance import proposal


def common_curve(a,b,target,global_db,strength):
    if not np.isfinite(strength) or not 0<=strength<=1:raise ValueError('invalid strength')
    k,x=style_curve(a,target,global_db,1.);_,y=style_curve(b,target,global_db,1.)
    x,y=np.asarray(x),np.asarray(y)
    # Abstain where the two performances require opposite adjustments.
    v=np.where(x*y>0,np.sign(x)*np.minimum(abs(x),abs(y)),0.)*strength
    return k,v.tolist()


def common_spectrum(a,b,target,strength):
    if not np.isfinite(strength) or not 0<=strength<=1:raise ValueError('invalid strength')
    # Use common tonal correction. Never create stereo width from mono evidence.
    x=proposal(a,target,strength);y=proposal(b,target,strength)
    h=(x[:,0]+y[:,0])*.5
    return np.column_stack((h,h,h,-h))
