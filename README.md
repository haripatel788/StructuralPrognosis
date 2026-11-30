# StructuralPrognosis

Independent research prototype inspired by PHATE-Net's use of pseudotime for progression analysis. This is not a reproduction of PHATE-Net or a validated structural prognosis model.

## Objectives

- Integrate structural damage measurements from MixerCSeg and inspection records from StructuralVCR.
- Construct comparable longitudinal damage trajectories.
- Develop a CPU-based relative progression baseline, distinct from elapsed time.
- Explore chronological forecasting and uncertainty using longitudinal observations.
- Evaluate against independent engineering annotations and held-out assets.

## Repository structure

- `research/`: feature validation, trajectories, progression and evaluation modules.
- `tests/`: CPU unit and integration tests.
- `examples/`: synthetic demonstration inputs only.
- `scripts/`: experiment entry points.

## Current status

Initial CPU baseline implemented. See ARCHITECTURE.md and RESEARCH.md for algorithms, experiment commands and limitations. No neural training, model inference or scientific validation has been completed. Python 3.10+ and standard library only.

## Research boundaries

Image-mask coverage is not physical crack width or structural capacity. Comparability requires consistent inspection conditions and verified registration. Pseudotime is not elapsed time or remaining useful life. Repairs and measurement variation may produce nonmonotonic observations. Real longitudinal data, calibrated measurements and expert validation are required before prognosis claims. Do not use this prototype for structural safety decisions.
