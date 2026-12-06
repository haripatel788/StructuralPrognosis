"""Transparent mask-coverage baselines, not learned PHATE-Net or safety predictions."""
from datetime import datetime
from math import isfinite, sqrt
from statistics import mean
from .structural_evidence import validate_inspection
from .temporal_comparison import compare_inspections
from .physics_prognosis import physics_forecast, generate_scenarios


def trajectory(records):
    if not isinstance(records, list) or len(records) < 2:
        raise ValueError('At least two chronological inspections required')
    validated = [validate_inspection(r) for r in records]
    start = datetime.fromisoformat(validated[0]['observed_at'])
    for a, b in zip(records, records[1:]):
        comparison = compare_inspections(a, b)
        if not comparison['comparable']:
            raise ValueError('Incomparable inspections: ' + '; '.join(comparison['limitations']))
    rows = []
    for r in validated:
        d = r['evidence']['damage']
        rows.append(dict(image_id=r['evidence']['image_id'], observed_at=r['observed_at'],
                         day=(datetime.fromisoformat(r['observed_at'])-start).total_seconds()/86400,
                         coverage=d['crack_area_percent'], regions=d['connected_regions_8']))
    return rows


def pseudotime(rows):
    """Within-trajectory min-max coverage ordering; not chronological time."""
    values = [r['coverage'] for r in rows]
    low, high = min(values), max(values)
    return [None if high == low else (v-low)/(high-low) for v in values]


def forecast(rows, horizon_days):
    if type(horizon_days) not in (int, float) or not isfinite(horizon_days) or horizon_days <= 0:
        raise ValueError('Positive finite horizon required')
    if len(rows) < 3:
        return dict(status='insufficient_observations', prediction=None, residual_rmse=None, interval=None)
    x, y = [r['day'] for r in rows], [r['coverage'] for r in rows]
    if horizon_days > x[-1]-x[0]:
        return dict(status='horizon_exceeds_observed_span', prediction=None, residual_rmse=None, interval=None)
    mx, my = mean(x), mean(y)
    sxx = sum((t-mx)**2 for t in x)
    slope = sum((t-mx)*(v-my) for t,v in zip(x,y))/sxx
    intercept = my-slope*mx
    residual = sqrt(sum((v-intercept-slope*t)**2 for t,v in zip(x,y))/(len(x)-2))
    target = x[-1]+horizon_days
    prediction = intercept+slope*target
    # Descriptive residual-based band, not a calibrated prediction interval.
    spread = residual*sqrt(1+1/len(x)+(target-mx)**2/sxx)
    clip = lambda v: max(0., min(100., v))
    return dict(status='baseline_estimate', prediction=clip(prediction), raw_prediction=prediction,
                slope_pp_per_day=slope, residual_rmse=residual, interval=[clip(prediction-2*spread),clip(prediction+2*spread)],
                persistence_prediction=y[-1], interval_kind='heuristic_unvalidated', clipped=not 0<=prediction<=100)


def analyze(records, horizon_days):
    rows = trajectory(records)
    ols = forecast(rows, horizon_days)
    phys = physics_forecast(rows, horizon_days)
    scenarios = generate_scenarios(rows, horizon_days, ols)
    return dict(trajectory=rows, pseudotime=pseudotime(rows), forecast=ols,
                physics_forecast=phys, scenarios=scenarios,
                limitation='Mask coverage only; asserted comparability is not registration. No physical deterioration, causal or safety prediction.')
