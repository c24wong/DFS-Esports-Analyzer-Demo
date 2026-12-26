# Prop Lens — Sports & Esports Analytics

**Multi-sport forecasting, data collection, market comparison and model research.**

Prop Lens is a private analytics platform that connects sports and esports
data, statistical projections, market prices and prospective model evaluation.
This repository is its public portfolio companion (formerly DFS Esports
Analytics). The runnable demo uses fictional data; the production collectors,
live data, model parameters and private research records are not published here.

## Sport and module coverage

| Sport | Capability in the private platform | Current status |
| --- | --- | --- |
| NBA | Single-game projections for points, rebounds, assists and made threes; shared distributions across multiple market thresholds | Implemented; ongoing model validation |
| NBA | Season-average Monte Carlo projections and scenario analysis | Research prototype; unvalidated |
| Valorant | Match/map-scope projections for kills and first kills, historical player performance, projection tracking and settlement | Implemented; ongoing model validation |
| NFL | Season production and usage forecasting | Planned; not implemented |

The public demo illustrates **NBA and Valorant** data normalization and market
comparison. It does not run the private forecasting models.

## Data collection and normalization

| Source / input | Data collected in the private platform |
| --- | --- |
| ESPN public feeds | NBA schedule, rosters, availability, current and prior-season player game logs, final statistics |
| VLR | Valorant historical series, maps, player performance and results |
| Kalshi and Polymarket Global | NBA market discovery, quote and fee information; order-book depth where available |
| The Odds API | FanDuel and Novig NBA player-prop quotes, subject to credentials, plan and coverage |
| PrizePicks and supported board inputs | Valorant active player-prop snapshots |
| Historical datasets | NBA season research inputs |

Source availability varies; indicative quotes are distinguished from verified
depth. Private API and collection access is not available in this public repository.

The pipeline normalizes event, player, statistic, scope, threshold, outcome, quote
and timestamp into a common schema. Identity and timing checks prevent unrelated
events or equivalent-looking but different prop definitions from being merged.
Missing or stale information is reported instead of guessed.

```mermaid
flowchart TD
    A[Schedules and historical results] --> C[Normalize and verify identity]
    B[Market and line snapshots] --> C
    C --> D[Sport-specific forecasting]
    C --> E[Market pricing]
    D --> F[Comparable outcomes and Edge Board]
    E --> F
    F --> G[Immutable pre-event forecast records]
    G --> H[Post-event settlement]
    H --> I[Accuracy and model evaluation]
    I --> J[New hypothesis and prospective validation]
```

## Edge Board — market comparison

The private Edge Board brings equivalent prop outcomes and their available
venue quotes together. It compares model-estimated probabilities with quoted
break-even probabilities, accounts for fees where known, exposes assumptions
and availability, and preserves original forecast and quote timestamps.

The portfolio explains three distinct concepts:

| Measure | Meaning |
| --- | --- |
| Directional stat gap | Difference between the projection and market threshold, in the statistic's units |
| Probability gap | Estimated selected-outcome probability minus fee-adjusted break-even probability |
| Hypothetical net expected value | Expected payout less cost and fees, under explicit payout assumptions |

For a fictional binary contract paying one unit on a win, the price plus fee is
the break-even probability. A 61% illustrative probability and a 55¢ quote with
a 2¢ fee imply a 4-percentage-point probability gap. This is a numerical
demonstration, not a real signal or evidence of a profitable model.

The public [Edge Board implementation](src/portfolio.py) normalizes 12 fictional
source snapshots into six NBA and Valorant market identities, joins independent
illustrative forecasts, and displays cross-source differences. It includes no
network requests, automated wagering, sizing recommendations or private models.

## Model improvement and validation

Forecasts are frozen before events, settled against later results and scored
on matching cohorts. Forecast quality, hypothetical net return and actual
execution are measured separately. Positive estimated gaps do not establish
realized profitability.

- [Research methodology](docs/RESEARCH_METHOD.md) — hypothesis, chronological holdout, immutable records, prospective confirmation and uncertainty.
- [Synthetic model comparison](docs/SYNTHETIC_RESULTS.md) — compare two model versions using the same 480 fictional resolved markets, fee-adjusted hypothetical returns and uncertainty.
- [Evaluation implementation](src/research_demo.py) — reproducible standard-library example.

One previously documented development snapshot contained 346 settled predictions
and 172 graded signals. Despite nearly unbiased projections, the 44.2%
directional hit rate did not establish a betting edge; larger absolute stat
gaps did not consistently outperform. This informed subsequent research on
matchup context, unique-market evaluation, calibration and the separation of
forecast error from economic value.

The synthetic model comparison likewise does not establish candidate
superiority: its paired uncertainty interval includes zero. It validates the
evaluation process, not the private models' profitability.

## Run the public dashboard

Install dependencies and launch from the repository root:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Explore the **Platform overview**, **Data collection**, **Edge Board**, **Model
research** and **Demo data** tabs. All displayed quote, forecast and settled
demo data are fictional.

Run the reproducible research report and tests:

```bash
python -m src.research_demo
python -m pytest
```

## Repository layout

```text
.
├── app.py                        # Public Streamlit multi-sport dashboard
├── src/
│   ├── portfolio.py              # Synthetic collection/normalization and edge comparison
│   ├── metrics.py                # Legacy evaluation calculations
│   └── research_demo.py          # Synthetic paired-model comparison
├── sample_data/
│   └── demo_predictions.csv      # Fictional settled Valorant observations
├── tests/
│   ├── test_portfolio.py         # Identity, timestamp, join and edge-math tests
│   ├── test_metrics.py           # Metric and stat-gap tests
│   └── test_research_demo.py     # Paired-model and return-evaluation tests
├── docs/
│   ├── ARCHITECTURE.md           # Multi-sport system design
│   ├── RESEARCH_METHOD.md        # Model evaluation design and process
│   └── SYNTHETIC_RESULTS.md      # Reproducible fictional example
└── .github/workflows/tests.yml   # CI
```

**Public demo technology:** Python, pandas, Streamlit, pytest, GitHub Actions.
The private platform also uses Python and Node/JavaScript workflows, persistent
database storage, provider-specific collectors and a hosted application.

## Public/private boundary

The repository intentionally excludes production collectors, account access,
credentials, private endpoints and configuration, proprietary forecasting
formulas, real market snapshots, player-history databases, and private
settlement implementations. The original Valorant demonstration is retained;
all newly generated public examples are synthetic.

Prop Lens is a research and engineering project. Neither the described
capabilities nor the public demo establishes a calibrated or profitable model.

Copyright © 2026 Christopher Wong. All rights reserved. See [NOTICE.md](NOTICE.md).
