import unittest
from sensor_agents import simulate, fit_trust, SensorAgent, evaluate


class SensorTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(simulate(20, 9), simulate(20, 9))

    def test_trust_bounds(self):
        trust = fit_trust(simulate(100, 7))
        self.assertEqual(len(trust), 3)
        self.assertTrue(all(0 <= t <= 1 for t in trust))

    def test_outlier_resistance(self):
        agent = SensorAgent([1, 1, 1], 2)
        alert, _, estimate = agent.decide([20, 20, 100])
        self.assertFalse(alert)
        self.assertLess(abs(estimate - 20), 0.1)
        self.assertTrue(agent.decide([25, 25, 25])[0])

    def test_metrics_account_for_all_samples(self):
        rows = simulate(100, 12)
        metrics, logs = evaluate(rows, SensorAgent([1, 1, 1], 2))
        self.assertEqual(sum(metrics[k] for k in ('true_positive', 'true_negative',
                         'false_positive', 'false_negative')), len(rows))
        self.assertEqual(len(logs), len(rows))


if __name__ == '__main__':
    unittest.main()
