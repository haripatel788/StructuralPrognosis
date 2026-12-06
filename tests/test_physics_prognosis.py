import json
import unittest
from pathlib import Path
from research.progression import analyze, trajectory
from research.physics_prognosis import physics_forecast, generate_scenarios


class PhysicsPrognosisTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_manifest.json').read_text())
        self.records = manifest[0]['inspections']
        self.rows = trajectory(self.records)

    def test_physics_forecast_estimate(self):
        res = physics_forecast(self.rows, 5)
        self.assertEqual(res['status'], 'baseline_estimate')
        self.assertGreater(res['prediction'], 28.0)
        self.assertEqual(len(res['interval']), 2)

    def test_physics_forecast_abstains_on_zero(self):
        rows = [dict(day=0, coverage=0.0), dict(day=5, coverage=2.0), dict(day=10, coverage=4.0)]
        self.assertEqual(physics_forecast(rows, 5)['status'], 'nonpositive_coverage')

    def test_scenarios_ordering(self):
        result = analyze(self.records, 5)
        scen = {s['scenario']: s['projected_coverage_pp'] for s in result['scenarios']['scenarios']}
        self.assertAlmostEqual(scen['post_repair_arrest'], 28.0)
        self.assertAlmostEqual(scen['baseline_loading'], 32.0)
        self.assertGreater(scen['increased_load'], scen['baseline_loading'])

    def test_scenarios_abstain_when_insufficient(self):
        result = analyze(self.records[:2], 5)
        self.assertEqual(result['scenarios']['status'], 'insufficient_observations')
        self.assertEqual(result['scenarios']['scenarios'], [])


if __name__ == '__main__':
    unittest.main()
