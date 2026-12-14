"""Opt-in anchor-aware training selection for native preset refinement.

Explore intermediate candidates freely but freeze the best eligible candidate
using only the training folds. The independent qualification gates stay external.
"""
import hashlib,math
import numpy as np
from unified_search import Tournament

# Existing chronological component tolerances; small fold-score slack permits
# a tradeoff inside training but does not change the external qualification gate.
TOLERANCES={'score':.025,'band_mae_db':.1,'envelope_mae_db':.1,'width_error_db':.1,'crest_error_db':.1,'lr_correlation_error':.02,'gain_to_match_db':.2}

def training_regressions(anchor,candidate):
    if set(anchor)!=set(candidate) or set(anchor)!={'all','first','last'}:raise ValueError('invalid training folds')
    errors=[]
    for fold in ('all','first','last'):
        for key,tol in TOLERANCES.items():
            b=float(anchor[fold][key]);q=float(candidate[fold][key])
            if not math.isfinite(b) or not math.isfinite(q):raise ValueError('nonfinite training metric')
            if key=='gain_to_match_db':b,q=abs(b),abs(q)
            if q>b+tol+1e-9:errors.append(f'{fold}/{key}')
    return errors

class GuardedRefinement(Tournament):
    """The exploration leader can differ from the final eligible candidate."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.anchor=None;self.eligible=None
    def offer(self,label,raw,lineage):
        if self.anchor is None and label!='locked':raise ValueError('locked anchor must be first')
        previous=list(self.survivors)
        q=super().offer(label,raw,lineage)
        if q is None:return None
        try:bad=training_regressions(q.metrics if self.anchor is None else self.anchor.metrics,q.metrics)
        except (ValueError,KeyError,TypeError) as e:
            self.survivors=previous
            self.rows[-1]['training_eligible']=False
            self.rows[-1]['training_regressions']=['invalid-metrics']
            raise ValueError('invalid training metrics') from e
        if self.anchor is None:self.anchor=q;self.eligible=q
        elif not bad and q.rank<self.eligible.rank-1e-9:self.eligible=q
        self.rows[-1]['training_regressions']=bad
        self.rows[-1]['training_eligible']=not bad
        return q
    def freeze(self):
        if self.eligible is None:raise RuntimeError('no locked training anchor')
        q=self.eligible;y=self.render(q.raw)
        if not np.array_equal(y,q.pcm):raise ValueError('nonrepeatable frozen native PCM')
        return q,dict(exploration_rank=self.survivors[0].rank,eligible_rank=q.rank,eligible_sha256=hashlib.sha256(q.raw).hexdigest(),independent=False,promotion=False)
    def finish(self):
        # Do not inherit the ordinary post-selection calibration path: it can
        # change the anchor-eligible bytes. Freeze exactly what was scored.
        q,info=self.freeze()
        return q.raw,dict(info,selected=q.label,selected_sha256=info['eligible_sha256'],rows=self.rows,rounds=self.rounds,native_training_renders=self.calls,deduplicated=self.hits,reference_feature_extractions=len(self.reference),train=q.metrics['all'],train_lu=q.lu,final_rank=q.rank,calibration_skipped=True,calibration_accepted=False)
