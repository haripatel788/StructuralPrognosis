"""Held-out chronological coverage error against persistence."""
from math import isfinite
from statistics import mean


def evaluate(cases):
    errors, baseline = [], []
    seen = set()
    for case in cases:
        cid = case['case_id']
        if not isinstance(cid,str) or not cid.strip() or cid in seen:
            raise ValueError('Unique case ID required')
        seen.add(cid)
        actual = case['actual']
        if type(actual) not in (int,float) or not isfinite(actual) or not 0<=actual<=100:
            raise ValueError('Invalid observed coverage')
        f = case['forecast']
        if f['status'] != 'baseline_estimate':
            continue
        errors.append(abs(f['prediction']-actual))
        baseline.append(abs(f['persistence_prediction']-actual))
    return dict(cases=len(seen), evaluated=len(errors), abstained=len(seen)-len(errors),
                mae_pp=mean(errors) if errors else None, persistence_mae_pp=mean(baseline) if baseline else None,
                limitation='Conditional error on forecastable cases; report abstentions separately.')
