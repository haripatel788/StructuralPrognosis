"""Run a synthetic or research manifest without loading AI models."""
import argparse
import json
from pathlib import Path
from research.progression import analyze, trajectory
from research.evaluation import evaluate


def run(manifest):
    if not isinstance(manifest,list) or not manifest:
        raise ValueError('Expected nonempty case array')
    results, labels, seen = [], [], set()
    for case in manifest:
        cid = case['case_id']
        if not isinstance(cid,str) or not cid.strip() or cid in seen:
            raise ValueError('Unique case ID required')
        seen.add(cid)
        records = case['inspections']
        horizon = case['horizon_days']
        # Holdout never enters fitting; check its identity, protocol and time.
        holdout = case.get('holdout')
        if holdout is not None:
            all_rows = trajectory(records+[holdout])
            if abs(all_rows[-1]['day']-all_rows[-2]['day']-horizon)>1e-8:
                raise ValueError('Holdout timestamp does not match horizon')
        result = analyze(records,horizon)
        results.append(dict(case_id=cid, **result))
        if holdout is not None:
            labels.append(dict(case_id=cid, actual=all_rows[-1]['coverage'],
                               forecast=result['forecast'],
                               physics_forecast=result['physics_forecast']))
    return dict(results=results, evaluation=evaluate(labels))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=run(json.loads(args.manifest.read_text()))
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result['evaluation'],indent=2))


if __name__=='__main__':
    main()
