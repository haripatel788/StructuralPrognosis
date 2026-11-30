# Research methodology

Reference inspiration: PHATE-Net: Differentiable Pseudotime Learning for Trustworthy Disease Trajectories in PET. This independent implementation tests a much simpler coverage-ordering baseline; it does not reproduce the paper's architecture or results.

## Reproduce the software checks

Python 3.10+; standard library only. From the repository root:

```bash
python3 -B -m unittest discover -s tests -v
bash run_prognosis.sh --manifest examples/synthetic_manifest.json --output results/smoke_test
```

The output directory must be new. The manifest is an array of cases with unique `case_id`, chronological `inspections`, positive `horizon_days`, and optional `holdout` inspection at the forecast horizon. Invalid cases stop the batch rather than silently dropping them. The synthetic case has coverage 20, 24, 28 percent at five-day intervals and a held-out value of 32 percent. It is deliberately linear and is not empirical evidence.

## Proposed scientific experiments

Collect repeated, registered inspections of the same regions with verified scale, loading, material and repair history. Validate segmentation against independent annotations. Split by asset before model selection; use chronological holdouts within evaluation assets and never use future observations to fit or normalize predictive features. Compare persistence, linear regression and future learned trajectory models. Report MAE, coverage of calibrated intervals, abstention rate and results by horizon and asset. Evaluate relative state ordering against independent expert labels separately from chronological forecasts.

## Limitations

Per-image max-normalized mask coverage is not calibrated confidence, physical crack width, structural capacity or remaining life. Matching identifiers are assertions, not image registration. The baseline ignores loading, repairs and environmental changes; nonmonotonic observations are retained. Relative state scores are within-series only and use all supplied observations, so they must not be used as prospective features without a training-only reference. The uncertainty band is heuristic and can collapse on synthetic linear data. The software does not certify structural safety. Actual upstream model outputs and real longitudinal data remain untested.
