import json
import unittest
from pathlib import Path
from research.evaluation import evaluate
from scripts.run_prognosis import run


class EvaluationTests(unittest.TestCase):
    def test_comparative_evaluation(self):
        manifest = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_manifest.json').read_text())
        out = run(manifest)['evaluation']
        self.assertEqual(out['evaluated'], 1)
        self.assertEqual(out['physics_evaluated'], 1)
        self.assertIsNotNone(out['physics_mae_pp'])
        self.assertAlmostEqual(out['mae_pp'], 0.0)
        self.assertEqual(out['persistence_mae_pp'], 4.0)

    def test_empty_evaluation_has_none_physics_mae(self):
        out = evaluate([])
        self.assertEqual(out['physics_evaluated'], 0)
        self.assertIsNone(out['physics_mae_pp'])


if __name__ == '__main__':
    unittest.main()
