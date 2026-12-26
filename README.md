# Prop Lens — Forecasting & Model Validation

**Public portfolio companion (originally DFS Esports Analytics).**

A public, sanitized demonstration of the analytical research workflow behind
Prop Lens, a sports and esports forecasting platform. The focus is reproducible
model evaluation, data quality, and evidence-based iteration.

The production platform is maintained in a private repository. This companion
project demonstrates the system design, evaluation methodology, and dashboard
experience without publishing proprietary collectors, model parameters, or
historical databases.

## What this demonstrates

- A reproducible evaluation pipeline for player-prop projections
- Immutable prediction snapshots and post-match settlement concepts
- Mean absolute error, directional bias, Brier score, and hit-rate reporting
- Edge-bucket analysis that tests whether larger model disagreements perform better
- A Streamlit dashboard built from sanitized synthetic data
- Unit tests and continuous integration for the public evaluation layer

## Research case study

The research workflow separates forecast accuracy, model improvement,
hypothetical economics, and actual execution. Baseline and candidate forecasts
are frozen before events and evaluated on matching cohorts after settlement.

- [Research methodology](docs/RESEARCH_METHOD.md) — from hypothesis to prospective confirmation, including data leakage prevention and price-band evaluation.
- [Synthetic model comparison](docs/SYNTHETIC_RESULTS.md) — reproducible example of comparing two model versions using the same 480 fictional markets, fee-adjusted hypothetical returns and uncertainty.
- [Evaluation implementation](src/research_demo.py) and [tests](tests/test_research_demo.py) — executable standard-library example.

The synthetic study does **not** demonstrate a profitable real-world model. In
fact, the paired uncertainty interval includes zero, so it does not establish
that the revised candidate improves forecast quality even in this constructed
example.

Reproduce the report:

```bash
python -m src.research_demo
python -m unittest discover -s tests -p test_research_demo.py -v
```

## Why the evaluation matters

The goal of the project is not to manufacture impressive backtests. It is to
test whether a model produces reliable forecasts and actionable decisions.

One previously documented development snapshot (separate from the synthetic example) contained 346 settled predictions and 172 graded
signals. The model was nearly unbiased, but its 44.2% directional hit rate did
not demonstrate a betting edge. The larger-edge buckets also failed to
outperform consistently. That result informed the next research priorities:
better matchup context, unique-market evaluation, calibration, and stricter
separation between projection error and betting value.

## Demo dashboard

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

Run the tests:

```bash
python -m pytest
```

## System architecture

```mermaid
flowchart TD
    A[Market snapshots] --> B[Normalization]
    C[Historical match data] --> D[Feature pipeline]
    B --> E[Projection engine]
    D --> E
    E --> F[Immutable predictions]
    F --> G[Automated settlement]
    G --> H[Evaluation and dashboard]
```

The private production implementation also includes source-specific collection,
verified player identity resolution, cached map history, conservative match
settlement, exception reports, and versioned prediction storage.

## Repository contents

```text
.
├── app.py                         # Public Streamlit dashboard
├── src/
│   ├── metrics.py                 # Reusable evaluation calculations
│   └── research_demo.py           # Synthetic paired-version evaluation
├── sample_data/
│   └── demo_predictions.csv       # Synthetic demonstration data
├── tests/
│   ├── test_metrics.py            # Metric and edge-bucket tests
│   └── test_research_demo.py      # Pairing and return-evaluation tests
├── docs/
│   ├── ARCHITECTURE.md            # Production-oriented design discussion
│   ├── RESEARCH_METHOD.md         # Evaluation design and process
│   └── SYNTHETIC_RESULTS.md       # Reproducible fictional example
└── .github/workflows/tests.yml    # CI test workflow
```

## Public/private boundary

This repository intentionally excludes:

- Live sportsbook or fantasy-platform collectors
- Credentials, endpoints requiring private access, and operational configuration
- Proprietary projection formulas and tuned parameters
- Player-history databases and real market snapshots
- Full automated-settlement matching logic
- Subscription, authentication, and payment infrastructure

The included dataset is synthetic and is provided only to exercise the public
dashboard and evaluation code.

## Technology

Python · pandas · Streamlit · pytest · GitHub Actions

## Responsible use

This project is an analytics and software-engineering demonstration. It does
not provide betting recommendations or guarantee profitability. Any future
commercial version would require validated pricing inputs, independent testing,
monitoring, jurisdiction-aware controls, and clear responsible-gaming safeguards.

## Copyright

Copyright © 2026 Christopher Wong. All rights reserved. See [NOTICE.md](NOTICE.md).
