"""Physics-inspired exponential growth baseline and counterfactual scenario generation."""
from math import exp, isfinite, log, sqrt
from statistics import mean

SCENARIO_FACTORS = {
    'baseline_loading': (1.0, 'Assumes continuation of observed loading and environment.'),
    'increased_load': (1.5, 'Illustrative 1.5x growth-rate multiplier under elevated cyclic/live load.'),
    'severe_exposure': (1.25, 'Illustrative 1.25x growth-rate multiplier under aggressive exposure.'),
    'post_repair_arrest': (0.0, 'Assumes effective repair arrests further coverage growth.'),
}


def physics_forecast(rows, horizon_days):
    """Fit log-linear exponential growth (Paris-law-inspired proxy) on positive coverage."""
    if type(horizon_days) not in (int, float) or not isfinite(horizon_days) or horizon_days <= 0:
        raise ValueError('Positive finite horizon required')
    if len(rows) < 3:
        return dict(status='insufficient_observations', prediction=None,
                    residual_log_rmse=None, interval=None)
    x = [r['day'] for r in rows]
    y = [r['coverage'] for r in rows]
    if horizon_days > x[-1] - x[0]:
        return dict(status='horizon_exceeds_observed_span', prediction=None,
                    residual_log_rmse=None, interval=None)
    if any(v <= 0 for v in y):
        return dict(status='nonpositive_coverage', prediction=None,
                    residual_log_rmse=None, interval=None)
    ly = [log(v) for v in y]
    mx, mly = mean(x), mean(ly)
    sxx = sum((t - mx) ** 2 for t in x)
    if sxx <= 0:
        return dict(status='degenerate_time_span', prediction=None,
                    residual_log_rmse=None, interval=None)
    rate = sum((t - mx) * (lv - mly) for t, lv in zip(x, ly)) / sxx
    intercept = mly - rate * mx
    residual_log = sqrt(sum((lv - intercept - rate * t) ** 2 for t, lv in zip(x, ly)) / (len(x) - 2))
    target = x[-1] + horizon_days
    log_pred = intercept + rate * target
    raw_pred = exp(min(log_pred, 20.0))
    spread_log = residual_log * sqrt(1 + 1 / len(x) + (target - mx) ** 2 / sxx)
    low_raw = exp(min(log_pred - 2 * spread_log, 20.0))
    high_raw = exp(min(log_pred + 2 * spread_log, 20.0))
    clip = lambda v: max(0.0, min(100.0, v))
    return dict(
        status='baseline_estimate',
        model='exponential_log_linear',
        prediction=clip(raw_pred),
        raw_prediction=raw_pred,
        growth_rate_per_day=rate,
        residual_log_rmse=residual_log,
        interval=[clip(low_raw), clip(high_raw)],
        persistence_prediction=y[-1],
        interval_kind='heuristic_unvalidated',
        clipped=not 0 <= raw_pred <= 100,
    )


def generate_scenarios(rows, horizon_days, base_forecast):
    """Generate counterfactual loading/repair scenarios from an OLS baseline."""
    if base_forecast.get('status') != 'baseline_estimate':
        return dict(status=base_forecast.get('status', 'unavailable'), scenarios=[])
    current_cov = rows[-1]['coverage']
    slope = base_forecast['slope_pp_per_day']
    clip = lambda v: max(0.0, min(100.0, v))
    scenarios = []
    for name, (factor, assumption) in SCENARIO_FACTORS.items():
        raw = current_cov + slope * factor * horizon_days
        scenarios.append(dict(
            scenario=name,
            rate_multiplier=factor,
            horizon_days=horizon_days,
            projected_coverage_pp=clip(raw),
            raw_projected_pp=raw,
            clipped=not 0 <= raw <= 100,
            assumption=assumption,
        ))
    return dict(
        status='scenarios_generated',
        scenarios=scenarios,
        limitation='Illustrative scenario multipliers only; not calibrated structural mechanics or FEA predictions.',
    )
