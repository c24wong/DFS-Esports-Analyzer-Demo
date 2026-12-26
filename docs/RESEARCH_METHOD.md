# Research methodology: testing whether a forecasting model improves

Prop Lens is a private sports analytics and forecasting research system. This
public companion documents the evaluation design and provides a reproducible,
synthetic demonstration. It is not a live model or evidence of a profitable
strategy.

## 1. Define the questions before evaluating

Separate four outcomes that are easily confused:

| Research question | Evidence |
|---|---|
| Does a forecast predict outcomes accurately? | MAE by statistic, Brier score, log loss, calibration |
| Does a revised model improve on the baseline? | Paired evaluation on identical markets, coverage, uncertainty and error analysis |
| Does the probability difference have economic value? | Timestamp-matched quotes, fees, hypothetical net returns, price bands, uncertainty |
| Was actual execution profitable? | A separate execution ledger with fills, exits, costs and realized returns |

A high hit rate or a large difference between a projected statistic and a
market threshold is not, by itself, evidence of economic value.

## 2. The iterative research lifecycle

```mermaid
flowchart TD
    A[Define hypothesis and baseline] --> B[Build with historical data]
    B --> C[Chronological holdout evaluation]
    C --> D[Freeze versions and evaluation rules]
    D --> E[Capture forecasts and prices before event]
    E --> F[Validate identity, time and coverage]
    F --> G[Settle against completed results]
    G --> H[Score all eligible forecasts]
    H --> I[Compare paired cohorts and price bands]
    I --> J{Evidence supports improvement?}
    J -->|Not established| K[Diagnose failure and formulate next hypothesis]
    J -->|Promising| L[Seek independent prospective confirmation]
    K --> A
    L --> D
```

### Build, validate, freeze

Use earlier observations to develop a baseline and a candidate. Reserve
chronologically later data for evaluation; avoid random splits that can leak
future information. Define the forecast unit, outcome, metrics, eligibility and
hypothetical return convention before looking at the evaluation results. Freeze
parameters and version identifiers. Treat exploratory tuning and confirmation
as different cohorts.

### Capture before the event

Record the event ID, market identity, threshold, forecast probability, model
version, creation time, scheduled start, quote time and available price.
Preserve original records and receipt identifiers; never recreate a missed
pregame forecast using information acquired during or after the event.

If two scans represent the same market, count a predefined eligible forecast
rather than counting repeated quotes as independent observations. Record coverage
and omissions. Missing inputs are reported, not guessed.

### Settle after the event

Match final results using stable event and player identities, statistic and
scope. Preserve pre-event timestamps when a schedule is revised and record the
revision separately. Flag ambiguous matches and unresolved outcomes rather than
forcing a settlement. Explicitly account for voids, pushes, DNPs or corrections
according to the applicable evaluation rules.

### Measure and compare

Score every eligible resolved forecast whether or not a simulated signal was
selected. Compare versions on the same market cohort and report excluded or
unmatched observations separately. Inspect performance across statistic, model,
confidence, price and date. Do not compare models using only their individually
selected signals when claiming a forecasting improvement.

Use Brier score for squared probability error, log loss for overconfident errors,
calibration buckets for reliability, and MAE for numeric forecasts within the
same statistic. Compare to meaningful baselines and report sample size plus
uncertainty. Use an event- or date-clustered uncertainty estimate when multiple
market outcomes share an event.

### Separate model quality from simulated and actual returns

For the simplified binary fixed-payout example in this repository, one
hypothetical contract costs the quoted price plus a fee and pays one unit when
the resolved outcome is true. Net return is payout minus the full cost. ROI is
total net return divided by total cost, not an average of individual ROIs.
Price-band breakdowns illustrate how a higher success rate can coexist with a
negative net return when the cost of successful outcomes is high.

The example does not model liquidity, slippage, actual fills, transaction timing,
pushes, voids, partial exits or correlated real-money exposure. These are
important constraints on any real performance study. A separate actual execution
ledger is required to measure realized results.

### Diagnose rather than cherry-pick

If a version fails to improve, inspect calibration, sample size, coverage,
lineup or availability changes, context, and settlement exceptions. Document
the hypothesis and the observed result. Freeze any new version and test it on a
fresh prospective cohort. Do not retroactively alter evaluation criteria or
reuse a failed confirmation sample as independent evidence.

## 3. What the public example demonstrates

Run from the repository root:

```bash
python -m src.research_demo
python -m unittest discover -s tests -p test_research_demo.py -v
```

The standard-library example creates 240 fictional events with two markets each,
two versions of pre-event forecasts, matching price assumptions and separate
outcome records. It validates market identity, paired coverage, timestamps and
finite valid pricing; rejects duplicate or unmatched data; computes all-market
Brier score, an illustrative fixed-convention simulation, price-band summaries
and a paired event bootstrap interval.

See the [reproducible output](SYNTHETIC_RESULTS.md). The candidate is constructed
with lower artificial forecast noise, yet the finite sample does not establish
an improvement. The example shows why a candidate should not be approved merely
because a theoretical design looks better or its simulated return is positive.

The production ingestion, forecasting, storage and settlement implementations,
historical data, private configuration and model parameters remain outside the
public companion. The public example does not implement a full chronological
training pipeline or an actual market or execution ledger. Its synthetic results
must not be presented as performance of the private models.
