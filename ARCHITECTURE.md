# Architecture

MixerCSeg damage reports enter the StructuralVCR inspection schema. The copied local validators and temporal comparison module preserve the existing interface without requiring cross-repository imports. Diagnosis is optional and is not a forecasting feature.

1. Validate identity, timestamps, damage fields and optional diagnosis.
2. Require chronological inspections with matching asset, region, mask dimensions, threshold, view, protocol and model identifiers.
3. Construct elapsed-day and coverage trajectories.
4. Normalize coverage within each trajectory to a relative state score (pseudotime baseline); constant trajectories are undefined. This is descriptive and not comparable across assets.
5. Fit ordinary least squares coverage versus elapsed days using at least three observations. Abstain for horizons longer than the observed span. Bound estimates to 0–100 percent; retain raw estimate and clipping flag.
6. Report residual-based heuristic bands, not calibrated confidence intervals. Zero residual does not establish certainty.
7. Evaluate future held-out observations against persistence using MAE in percentage points. Never fit on the holdout. Report abstentions separately.

No PHATE embedding, differentiable training, neural inference or structural mechanics model is implemented. The prototype is a baseline for later research, not a reproduction of PHATE-Net.
