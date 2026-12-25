"""Synthetic engineering benchmark. No patient records or clinical use."""
import hashlib
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED = 410
FEATURES = ("signal_a", "signal_b", "signal_c")


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def cohort(year, size=1000):
    # One independent fictional subject per row, with a fully observed year.
    rng = random.Random(SEED + year)
    for i in range(size):
        a, b, c = [rng.gauss(0, 1) for _ in FEATURES]
        a += 0.15 * (year - 2022)
        risk = sigmoid(-1.6 + a + 0.65 * b - 0.3 * c)
        yield (year, i), (1, a, b, c), int(rng.random() < risk)


def predict(weights, x):
    return sigmoid(sum(w * v for w, v in zip(weights, x, strict=True)))


def train(rows):
    weights = [0.0] * 4
    for _ in range(120):
        gradient = [0.0] * 4
        for _, x, y in rows:
            error = predict(weights, x) - y
            for j, value in enumerate(x):
                gradient[j] += error * value
        weights = [w - 0.4 * g / len(rows) for w, g in zip(weights, gradient)]
    return weights


def evaluate(rows, weights, baseline):
    errors = [(predict(weights, x) - y) ** 2 for _, x, y in rows]
    naive = [(baseline - y) ** 2 for _, _, y in rows]
    return {"n": len(rows), "brier": round(sum(errors) / len(rows), 6),
            "baseline_brier": round(sum(naive) / len(rows), 6)}


def approved(metrics):
    return all(0 <= m["brier"] < m["baseline_brier"] <= 1
               for m in (metrics["validation"], metrics["test"]))


def build():
    rows = list(cohort(2022))
    weights = train(rows)
    baseline = sum(y for _, _, y in rows) / len(rows)
    scores = {name: evaluate(list(cohort(year)), weights, baseline)
              for name, year in [("validation", 2023), ("test", 2024)]}
    artifact = {"features": FEATURES, "weights": weights, "seed": SEED}
    payload = json.dumps(artifact, sort_keys=True).encode()
    report = {"metrics": scores, "approved": approved(scores),
              "model_sha256": hashlib.sha256(payload).hexdigest()}
    if not report["approved"]:
        raise RuntimeError(report)
    return payload, report


if __name__ == "__main__":
    payload, report = build()
    (ROOT / "model.json").write_bytes(payload)
    (ROOT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
