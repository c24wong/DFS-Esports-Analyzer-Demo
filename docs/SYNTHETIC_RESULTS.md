# Synthetic model-comparison example

Fictional data only. No live markets, real-money trades, or evidence of a real profitable model.

| Model | Forecasts | Brier ↓ | Hypothetical signals | Hit rate | Net return* | ROI* |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 480 | 0.2135 | 137 | 56.9% | +4.93 | 6.7% |
| candidate | 480 | 0.2138 | 74 | 43.2% | +0.94 | 3.0% |

Paired Brier improvement (baseline − candidate), event-clustered 95% bootstrap interval: [-0.0080, +0.0072].

| Model | Quoted price | Forecasts | Signals | Hit rate | ROI* |
|---|---|---:|---:|---:|---:|
| baseline | 40–59¢ | 167 | 43 | 58.1% | 10.8% |
| baseline | 60¢ and above | 179 | 58 | 69.0% | -1.8% |
| baseline | Below 40¢ | 134 | 36 | 36.1% | 32.8% |
| candidate | 40–59¢ | 167 | 23 | 65.2% | 24.8% |
| candidate | 60¢ and above | 179 | 13 | 69.2% | 2.7% |
| candidate | Below 40¢ | 134 | 38 | 21.1% | -22.2% |

*Simulated one-contract payout less quoted cost and fixed fee. The price policy is illustrative and fixed before generating outcomes. No trading or sizing recommendation.

The candidate's lower artificial forecast noise is deliberately built into the simulation. This validates the evaluation mechanics, not an actual predictive advantage. A positive simulated ROI is not a promotion criterion on its own.
