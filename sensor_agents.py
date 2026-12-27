"""Trust-aware industrial sensor monitoring simulation. Python 3.10+, stdlib only."""
import argparse
import csv
import json
import math
import random
import statistics
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Sample:
    values: tuple[float, ...]
    healthy: tuple[bool, ...]
    anomaly: bool


def simulate(count, seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(count):
        anomaly = rng.random() < 0.18
        fault = rng.choice([-1, 1]) * rng.uniform(3.5, 6.5) if anomaly else 0.0
        # Three redundant temperature sensors with different noise levels.
        healthy = tuple(rng.random() > p for p in (0.03, 0.08, 0.16))
        values = tuple(20 + fault + rng.gauss(0, noise) +
                       (0 if good else rng.choice([-1, 1]) * rng.uniform(5, 10))
                       for noise, good in zip((0.55, 0.85, 1.15), healthy))
        rows.append(Sample(values, healthy, anomaly))
    return rows


def fit_trust(calibration):
    # Calibration supplies independently verified sensor health labels.
    return [sum(r.healthy[i] for r in calibration) / len(calibration)
            for i in range(3)]


class SensorAgent:
    def __init__(self, trust, threshold):
        self.trust = trust
        self.threshold = threshold

    def decide(self, values):
        # Median limits the influence of a single faulty redundant sensor.
        median = statistics.median(values)
        weights = [t / (1 + abs(v - median) ** 2) for v, t in zip(values, self.trust)]
        estimate = sum(v * w for v, w in zip(values, weights)) / sum(weights)
        score = abs(estimate - 20)
        return score >= self.threshold, score, estimate


def evaluate(rows, agent):
    tp = tn = fp = fn = 0
    logs = []
    timings = []
    for i, row in enumerate(rows):
        start = time.perf_counter_ns()
        predicted, score, estimate = agent.decide(row.values)
        timings.append((time.perf_counter_ns() - start) / 1000)
        if row.anomaly and predicted:
            tp += 1
        elif row.anomaly:
            fn += 1
        elif predicted:
            fp += 1
        else:
            tn += 1
        logs.append(dict(sample=i, sensors=list(row.values), truth=row.anomaly,
                         alert=predicted, score=score, estimate=estimate))
    def ratio(a, b):
        return a / b if b else 0.0
    metrics = dict(samples=len(rows), true_positive=tp, true_negative=tn,
                   false_positive=fp, false_negative=fn,
                   accuracy=ratio(tp + tn, len(rows)), precision=ratio(tp, tp + fp),
                   recall=ratio(tp, tp + fn), false_positive_rate=ratio(fp, fp + tn),
                   mean_decision_us=statistics.mean(timings),
                   p95_decision_us=sorted(timings)[math.ceil(.95 * len(timings)) - 1])
    return metrics, logs


def run_experiment(samples, seed):
    if samples < 1:
        raise ValueError('samples must be positive')
    calibration = simulate(1000, seed)
    validation = simulate(1000, seed + 1)
    test = simulate(samples, seed + 2)
    trust = fit_trust(calibration)
    # Select threshold on validation only, maximizing balanced accuracy.
    def quality(threshold):
        m, _ = evaluate(validation, SensorAgent(trust, threshold))
        return (m['recall'] + 1 - m['false_positive_rate']) / 2
    threshold = max((1.5, 2, 2.5, 3, 3.5, 4), key=quality)
    metrics, logs = evaluate(test, SensorAgent(trust, threshold))
    report = dict(seed=seed, sensor_trust=trust, threshold=threshold, metrics=metrics)
    return report, logs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--samples', type=int, default=2000)
    parser.add_argument('--output', type=Path, default=Path('results'))
    args = parser.parse_args()
    if args.samples < 1:
        parser.error('--samples must be positive')
    report, logs = run_experiment(args.samples, args.seed)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    with (args.output / 'decisions.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(logs[0]))
        writer.writeheader()
        writer.writerows(logs)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
