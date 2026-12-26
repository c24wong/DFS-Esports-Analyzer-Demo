# Prop Lens — Sports & Esports Analytics

A multi-sport analytics platform for collecting data, forecasting player performance, comparing market prices, and testing model improvements.

This is the public portfolio demo. It uses fictional data; live collectors, private models, credentials and research records remain private.

## Sport coverage

| Sport | Capabilities | Status |
| --- | --- | --- |
| NBA | Game-level points, rebounds, assists and made threes | Implemented privately |
| NBA | Season-long Monte Carlo forecasts | Research prototype |
| Valorant | Kills, first kills, map and series projections | Implemented privately |
| NFL | Season production and usage forecasts | Planned |

## Data collection

| Source | Data |
| --- | --- |
| ESPN | NBA schedules, rosters, player histories and results |
| VLR | Valorant match, map and player histories |
| Kalshi / Polymarket Global | NBA markets, prices, fees and available depth |
| The Odds API | Supported FanDuel and Novig quotes |
| PrizePicks / board inputs | Valorant player-prop snapshots |

Private integrations depend on provider availability and access. The demo shows how source snapshots are normalized, matched to forecasts, and validated without calling live APIs.

## Architecture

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

[System design and data pipeline](docs/ARCHITECTURE.md)

## Edge Board

Compare estimated outcome probabilities with market break-even probabilities across sources.

- **Stat gap:** projection versus threshold in the statistic's units.
- **Probability gap:** estimated outcome probability minus fee-adjusted break-even.
- **Expected value:** hypothetical expected payout minus cost and fees.

The interactive demo includes six fictional NBA and Valorant markets and twelve quotes. It illustrates transparent comparison, not real trading opportunities.

## Model research

Freeze pre-event forecasts, settle against results, and compare matched model versions on the same outcomes. Track accuracy, calibration, price-band performance and uncertainty separately from actual returns.

- [Research methodology](docs/RESEARCH_METHOD.md)
- [Synthetic 480-market model comparison](docs/SYNTHETIC_RESULTS.md)
- [Reproducible evaluation code](src/research_demo.py)

An earlier documented study graded 172 signals from 346 settled forecasts; its 44.2% directional hit rate did not establish a profitable edge. The synthetic comparison also does not establish candidate superiority. Neither sample proves real-world profitability.

## Run the demo

From the repository root, create and activate a Python virtual environment, then run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The dashboard includes **Platform Overview**, **Data Collection**, **Edge Board**, **Model Research** and **Demo Data**.

```bash
python -m src.research_demo
python -m pytest
```

**Public stack:** Python, pandas, Streamlit, pytest, GitHub Actions.

**Private platform:** Python, Node/JavaScript, provider integrations, persistent storage and a hosted application.

All public demo data is fictional. NBA season forecasts are unvalidated, NFL is roadmap-only, and private probabilities are not established fair probabilities. No automated wagering or actual performance claims.

Copyright © 2026 Christopher Wong. All rights reserved. See [NOTICE.md](NOTICE.md).
