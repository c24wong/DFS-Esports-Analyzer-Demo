# Prop Lens — Multi-sport platform architecture

## Design goals

The private platform separates collection, normalization, sport-specific
forecasting, quote comparison, forecast storage, settlement and evaluation.
Each layer has distinct inputs, quality checks and outputs. The public
companion implements sanitized examples of normalization, comparison and
evaluation; it does not publish the production infrastructure.

## Collection and sport-specific modeling

| Layer | NBA | Valorant |
| --- | --- | --- |
| Schedule and identity | Game, team, roster and player identities | Series, team, map and player identities |
| Historical inputs | Player game logs, minutes, box-score statistics and availability flags | Player/map/series history and kills/first-kills performance |
| Market input | NBA player-prop thresholds, quotes, fee metadata and depth where available | Active player-prop snapshots and map/series scope |
| Forecast output | Player/stat distributions and threshold probabilities | Player projections and estimated probabilities for matching scopes |
| Settlement | Verified final player statistics with participation and rule checks | Verified match/map results with scope and substitution checks |

NBA Season Lab is a separate season-average research prototype; its output is
not a substitute for single-game probabilities. NFL season forecasting is
planned, not implemented. See the [README](../README.md) for data-source
coverage and status.

## Normalization and joins

A canonical comparison identity includes sport, event, player, statistic,
scope, threshold and outcome side. The same event can have multiple independent
market quotes without turning them into multiple unique forecasts. Prices and
fees retain source identity and capture time; different scopes, sides and
thresholds remain distinct.

The public fixture illustrates two source labels for the same canonical
statistic. It rejects unsupported scopes, ambiguous non-half-point thresholds,
non-finite prices, duplicate source quotes, late snapshots and missing
forecast joins. Production additionally validates stable provider identities,
availability, rule fingerprints, freshness, settlement conventions and source
coverage. Indicative reference prices and executable depth are not equivalent.

## Market comparison and edge

Sport-specific projection units are not comparable with a probability
percentage. Prop Lens separates:

- Directional projection minus threshold (statistic units).
- Estimated probability of the selected outcome.
- Quote-derived break-even probability under the venue's payout convention.
- Fee-adjusted difference between estimated probability and break-even.
- Hypothetical net return under documented pricing assumptions.

The public example uses fictional fixed-payout contracts with transparent fees
and no pushes. Real venues can have different rules, liquidity and fees.
The private model's current estimated probabilities are not established fair
probabilities, and no favorable-looking gap alone establishes economic value.

## Immutable snapshots and settlement

Forecasts retain the original outcome definition, inputs, model version,
probability and capture time. Recomputing an old forecast with later data
would introduce look-ahead bias. Settlement uses stable event/player identity,
the original statistic and scope, and verified final results. Unresolved or
ambiguous matches are reviewed rather than forced, including schedule changes,
missing maps and nonparticipation.

## Evaluation and continuous improvement

Forecast quality (error and calibration), paired-version improvement,
hypothetical value and actual execution are separate research questions.
Evaluate all eligible outcomes, not merely selected signals. Use matched
cohorts, chronology, baseline comparison, price bands and uncertainty before
drawing conclusions. See [research methodology](RESEARCH_METHOD.md) and the
[synthetic example](SYNTHETIC_RESULTS.md).

## Public scope

The public dashboard contains data-source descriptions, fictional raw snapshots,
canonical records, an interactive Edge Board comparison, and reproducible
synthetic model evaluation. No live network requests, credentials, private
model logic, real price history, order execution or account information are
included.
