"""Train-only allocation decisions and reversible native rack proposals."""
import copy
import numpy as np


def route_root_limit(pitch,room,limit):
    if type(limit) is not int or limit<8:raise ValueError('invalid limit')
    return min(5 if pitch is not None and room else 15,limit-3)


def wants_joint(folds):
    v=[float(folds[k]['crest_error_db']) for k in ('all','first','last')]
    if not all(np.isfinite(v)) or min(v)<0:raise ValueError('invalid crest error')
    return max(v)>=2.


def gate_variants(doc):
    """Local timing/threshold probes for an already-enabled microphone gate."""
    g=doc['globals']
    if not g.get('micGateOn',False):return
    th=float(g.get('micGateThreshold',-65.));hold=float(g.get('micGateHold',55.));rel=float(g.get('micGateRelease',160.))
    if not all(np.isfinite([th,hold,rel])) or not (-80<=th<=-10 and 0<=hold<=250 and 20<=rel<=1000):return
    for label,key,v in [('gate-threshold-down','micGateThreshold',max(-80.,th-3.)),('gate-threshold-up','micGateThreshold',min(-10.,th+3.)),('gate-release-short','micGateRelease',max(20.,rel*.7)),('gate-release-long','micGateRelease',min(1000.,rel*1.4)),('gate-hold-short','micGateHold',max(0.,hold*.6)),('gate-hold-long','micGateHold',min(250.,hold*1.5))]:
        d=copy.deepcopy(doc);d['globals'][key]=v
        if d!=doc:yield label,d
