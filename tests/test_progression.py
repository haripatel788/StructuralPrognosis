import json
import unittest
from copy import deepcopy
from pathlib import Path
from research.progression import analyze, trajectory, forecast, pseudotime
from research.evaluation import evaluate
from scripts.run_prognosis import run


class ProgressionTests(unittest.TestCase):
    def setUp(self):
        self.manifest=json.loads((Path(__file__).resolve().parents[1]/'examples/synthetic_manifest.json').read_text())
        self.records=self.manifest[0]['inspections']

    def test_linear(self):
        result=analyze(self.records,5)
        self.assertAlmostEqual(result['forecast']['prediction'],32)
        self.assertEqual(result['pseudotime'],[0,.5,1])

    def test_constant(self):
        self.assertEqual(pseudotime([dict(coverage=5)]*3),[None]*3)

    def test_nonmonotonic(self):
        self.assertEqual(pseudotime([dict(coverage=v) for v in [5,10,5]]),[0,1,0])

    def test_two(self):
        self.assertIsNone(analyze(self.records[:2],5)['forecast']['prediction'])

    def test_horizon(self):
        self.assertEqual(analyze(self.records,11)['forecast']['status'],'horizon_exceeds_observed_span')

    def test_bad_horizon(self):
        with self.assertRaises(ValueError): analyze(self.records,float('nan'))

    def test_order(self):
        with self.assertRaises(ValueError): trajectory(self.records[::-1])

    def test_protocol(self):
        self.records[1]['imaging_context']=None
        with self.assertRaises(ValueError): trajectory(self.records)

    def test_immutable(self):
        before=deepcopy(self.manifest)
        run(self.manifest)
        self.assertEqual(before,self.manifest)

    def test_holdout(self):
        result=run(self.manifest)['evaluation']
        self.assertAlmostEqual(result['mae_pp'],0)
        self.assertEqual(result['persistence_mae_pp'],4)

    def test_holdout_time(self):
        self.manifest[0]['horizon_days']=4
        with self.assertRaises(ValueError): run(self.manifest)

    def test_duplicate(self):
        with self.assertRaises(ValueError): run(self.manifest*2)

    def test_empty_evaluation(self):
        self.assertIsNone(evaluate([])['mae_pp'])

    def test_abstention(self):
        self.assertEqual(evaluate([dict(case_id='a',actual=20,forecast=forecast(trajectory(self.records[:2]),5))])['abstained'],1)
