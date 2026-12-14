"""Train-only absolute level and gate proposals for native preset bytes.

The historical RMS-normalized shape score remains unchanged. Gate decisions
use actual native renders; no offline gate DSP, no blanket mic-gate enable.
"""
from math import isfinite
import numpy as np
import pyloudnorm as ln
from native_package_io import decode, encode


def level_evidence(reference, candidate, rate=44100):
    t,y=(np.asarray(v,dtype=np.float64) for v in (reference,candidate))
    if (type(rate) is not int or not 32000<=rate<=192000 or t.shape!=y.shape
            or t.ndim!=2 or t.shape[1]!=2 or len(t)<rate or not all(np.isfinite(v).all() for v in (t,y))):
        raise ValueError('expected aligned finite stereo training audio')
    meter=ln.Meter(rate)
    lu=float(meter.integrated_loudness(y)-meter.integrated_loudness(t))
    if not isfinite(lu):raise ValueError('undefined loudness')
    db=lambda p:10*np.log10(np.maximum(p,1e-16))
    rms=float(db(np.mean(y*y))-db(np.mean(t*t)))
    n=round(rate*.02)
    a,b=(db(np.mean(v[:len(v)//n*n].reshape(-1,n,2)**2,axis=(1,2))) for v in (t,y))
    b=b-rms;quiet=a<-60;active=a>-40
    return dict(lu=lu,rms=rms,quiet_frames=int(quiet.sum()),
                leak_frames=int(np.sum(quiet&(b>-60))),dropout_frames=int(np.sum(active&(b<-60))),
                quiet_mae=float(np.mean(abs(np.maximum(a[quiet],-100)-np.maximum(b[quiet],-100)))) if quiet.any() else 0.,
                active_mae=float(np.mean(abs(a[active]-b[active]))) if active.any() else 0.)


def final_trim(raw, evidence):
    """Edit only native global output gain. Never touch internal mix or input."""
    d=decode(raw);g=d['globals']['outputDb'];lu=evidence['lu']
    if not all(type(v) in (float,int) and isfinite(v) for v in (g,lu)) or not -24<=g<=24:
        raise ValueError('invalid measured gain')
    new=float(np.clip(g+np.clip(-lu,-12,12),-24,24))
    if abs(new-g)<.05:return raw
    d['globals']['outputDb']=new
    return encode(d)


def toggle_gate(raw):
    d=decode(raw);state=d['globals'].get('micGateOn',False)
    if type(state) is not bool:raise ValueError('invalid mic gate state')
    d['globals']['micGateOn']=not state
    return encode(d)


def gate_improves(old,new,old_score,new_score):
    """Quiet/active guard is additional training evidence, not qualification."""
    if not all(isfinite(v) for v in (old_score,new_score)):return False
    return (new_score<old_score-.015 and new['leak_frames']<=old['leak_frames']
            and new['quiet_mae']<=old['quiet_mae']+.1 and new['active_mae']<=old['active_mae']+.15
            and new['dropout_frames']<=old['dropout_frames'])
