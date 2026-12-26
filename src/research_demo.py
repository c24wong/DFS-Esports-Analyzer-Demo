"""Reproducible synthetic study of forecast quality and hypothetical net return.

This is an evaluation harness, not a live model, price feed or recommendation.
The example uses resolved binary outcomes and a fixed one-contract simulation.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from statistics import mean


@dataclass(frozen=True)
class Forecast:
    event_id: str
    market_id: str
    model: str
    captured_at: datetime
    starts_at: datetime
    probability: float
    price: float
    fee: float


@dataclass(frozen=True)
class Outcome:
    event_id: str
    market_id: str
    resolved_at: datetime
    won: int


MODELS = ("baseline", "candidate")
MIN_GAP = 0.05  # Demonstration rule fixed before generating any outcomes.


def synthetic_study(seed: int = 42, events: int = 240):
    """Generate fictional pre-event forecasts and independent settlement records.

    The candidate deliberately has a different noise level in the artificial
    data-generating process. Results describe only this constructed experiment.
    """
    rng = random.Random(seed)
    forecasts, outcomes = [], []
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(events):
        begins = start + timedelta(days=i // 4, hours=(i % 4) * 4)
        event = f"synthetic-{i + 1:04d}"
        for market in ("A", "B"):
            latent = rng.uniform(0.20, 0.80)
            price = round(max(0.10, min(0.90, latent + rng.uniform(-0.10, 0.10))), 2)
            for model, fuzz in (("baseline", 0.16), ("candidate", 0.06)):
                p = max(0.01, min(0.99, latent + rng.uniform(-fuzz, fuzz)))
                forecasts.append(Forecast(event, market, model, begins - timedelta(hours=1),
                                          begins, p, price, 0.02))
            outcomes.append(Outcome(event, market, begins + timedelta(hours=3),
                                    int(rng.random() < latent)))
    return forecasts, outcomes


def validate_and_pair(forecasts, outcomes):
    """Fail closed on duplicate, late, unmatched or inconsistent records."""
    by_key, settled = defaultdict(dict), {}
    for result in outcomes:
        key = (result.event_id, result.market_id)
        if (key in settled or result.won not in (0, 1)
                or result.resolved_at.utcoffset() is None):
            raise ValueError("Duplicate or invalid outcome")
        settled[key] = result
    for f in forecasts:
        key = (f.event_id, f.market_id)
        if f.model not in MODELS or f.model in by_key[key]:
            raise ValueError("Unknown or duplicate model forecast")
        if (f.captured_at.utcoffset() is None or f.starts_at.utcoffset() is None
                or not f.captured_at < f.starts_at):
            raise ValueError("Forecast must be timestamped before event start")
        if not all(math.isfinite(v) for v in (f.probability, f.price, f.fee)):
            raise ValueError("Non-finite input")
        if not (0 <= f.probability <= 1 and 0 < f.price < 1
                and f.fee >= 0 and f.price + f.fee < 1):
            raise ValueError("Invalid probability or price")
        by_key[key][f.model] = f
    if not by_key or set(by_key) != set(settled):
        raise ValueError("Unmatched or empty settlement cohort")
    paired = []
    for key, versions in sorted(by_key.items()):
        if set(versions) != set(MODELS):
            raise ValueError("Model coverage differs within the paired cohort")
        a, b = (versions[m] for m in MODELS)
        if (a.starts_at, a.captured_at, a.price, a.fee) != (b.starts_at, b.captured_at, b.price, b.fee):
            raise ValueError("Models must share the same captured market and price")
        result = settled[key]
        if result.resolved_at < a.starts_at:
            raise ValueError("Settlement precedes event")
        paired.append((a, b, result.won))
    return paired


def price_bucket(price):
    if price < 0.40:
        return "Below 40¢"
    if price < 0.60:
        return "40–59¢"
    return "60¢ and above"


def summarize(items):
    # Forecast scoring covers ALL eligible resolved markets, not just signals.
    brier = mean((f.probability - y) ** 2 for f, y in items)
    selected = [(f, y) for f, y in items
                if f.probability - f.price - f.fee >= MIN_GAP - 1e-12]
    cost = sum(f.price + f.fee for f, _ in selected)
    payout = sum(y for _, y in selected)
    return {"forecasts": len(items), "brier": brier, "signals": len(selected),
            "hit_rate": payout / len(selected) if selected else None,
            "cost": cost, "net": payout - cost,
            "roi": (payout - cost) / cost if cost else None}


def paired_brier_interval(paired, seed=13, repetitions=1000):
    """Descriptive percentile bootstrap of the paired difference, by event.

    Baseline minus candidate: positive means lower candidate Brier score.
    This does not adjust for searching over alternative model specifications.
    """
    events = defaultdict(list)
    for a, b, y in paired:
        events[a.event_id].append((a.probability - y) ** 2 - (b.probability - y) ** 2)
    groups = list(events.values())
    if len(groups) < 2:
        return None
    rng = random.Random(seed)
    differences = []
    for _ in range(repetitions):
        sample = [d for _ in groups for d in rng.choice(groups)]
        differences.append(mean(sample))
    differences.sort()
    return differences[int(0.025 * repetitions)], differences[int(0.975 * repetitions) - 1]


def evaluate(forecasts, outcomes):
    paired = validate_and_pair(forecasts, outcomes)
    result = {}
    for i, name in enumerate(MODELS):
        items = [(pair[i], pair[2]) for pair in paired]
        buckets = defaultdict(list)
        for f, y in items:
            buckets[price_bucket(f.price)].append((f, y))
        result[name] = {"overall": summarize(items),
                        "price_buckets": {k: summarize(v) for k, v in buckets.items()}}
    return result, paired_brier_interval(paired)


def percent(value):
    return "N/A" if value is None else f"{value:.1%}"


def report():
    result, interval = evaluate(*synthetic_study())
    lines = ["# Synthetic model-comparison example", "",
             "Fictional data only. No live markets, real-money trades, or evidence of a real profitable model.",
             "", "| Model | Forecasts | Brier ↓ | Hypothetical signals | Hit rate | Net return* | ROI* |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, content in result.items():
        s = content["overall"]
        lines.append(f"| {name} | {s['forecasts']} | {s['brier']:.4f} | {s['signals']} | "
                     f"{percent(s['hit_rate'])} | {s['net']:+.2f} | {percent(s['roi'])} |")
    if interval:
        lines += ["", f"Paired Brier improvement (baseline − candidate), event-clustered 95% "
                  f"bootstrap interval: [{interval[0]:+.4f}, {interval[1]:+.4f}]."]
    lines += ["", "| Model | Quoted price | Forecasts | Signals | Hit rate | ROI* |",
              "|---|---|---:|---:|---:|---:|"]
    for name, content in result.items():
        for bucket, s in sorted(content["price_buckets"].items()):
            lines.append(f"| {name} | {bucket} | {s['forecasts']} | {s['signals']} | "
                         f"{percent(s['hit_rate'])} | {percent(s['roi'])} |")
    lines += ["", "*Simulated one-contract payout less quoted cost and fixed fee. The price policy "
              "is illustrative and fixed before generating outcomes. No trading or sizing recommendation.",
              "", "The candidate's lower artificial forecast noise is deliberately built into the simulation. "
              "This validates the evaluation mechanics, not an actual predictive advantage. "
              "A positive simulated ROI is not a promotion criterion on its own."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(report(), end="")
