"""Train-internal model selection. Never sees complete-reference scores.
The later search fold can veto a candidate, not fit its coefficients. Neither
fold is independent qualification. Only exact native renders are scored.
"""
import math
from dataclasses import dataclass

COMPONENTS={'band_mae_db':.10,'envelope_mae_db':.10,'width_error_db':.10,'crest_error_db':.10,'lr_correlation_error':.02}

@dataclass(frozen=True)
class FoldResult:
    fit: dict
    search: dict
    whole: dict
    loudness_delta_lu: float

    def rank(self):
        values=[self.fit['score'],self.search['score'],self.whole['score'],self.loudness_delta_lu]
        if not all(math.isfinite(v) for v in values) or min(values[:3])<0:
            raise ValueError('invalid fold score')
        return .50*values[2]+.35*values[1]+.15*max(values[0],values[1])+.025*abs(values[3])


def eligible(candidate, anchor, *, tolerance=.025):
    """Conservative continuation: no worse search fold or component errors."""
    if not math.isfinite(tolerance) or not 0<=tolerance<=.1:raise ValueError('invalid tolerance')
    if candidate.rank()>=anchor.rank()-.003:return False
    if candidate.search['score']>anchor.search['score']+tolerance:return False
    if candidate.whole['score']>=anchor.whole['score']-.001:return False
    if abs(candidate.loudness_delta_lu)>abs(anchor.loudness_delta_lu)+.25:return False
    for key,limit in COMPONENTS.items():
        for a,b in ((candidate.search,anchor.search),(candidate.whole,anchor.whole)):
            if not math.isfinite(a[key]) or not math.isfinite(b[key]) or a[key]>b[key]+limit:return False
    return True
