"""Synthetic cross-sport collection, normalization and price comparison demo.

No external network requests or real provider quotes are used. The fixture
forecasts are illustrative inputs, not outputs of the private model.
"""
from datetime import datetime
from math import isfinite

CAPABILITIES = [
    ("NBA", "Single-game player projections", "Points, rebounds, assists, made threes",
     "Implemented in private platform; synthetic edge demo"),
    ("NBA", "Season Lab", "Season-average distributions and scenario research",
     "Private research prototype; not validated"),
    ("Valorant", "Esports match / map projections", "Kills, first kills; map and series scopes",
     "Implemented in private platform; synthetic edge and evaluation demo"),
    ("NFL", "Season Lab", "Season production and usage forecasts",
     "Roadmap only; not implemented"),
]

DATA_SOURCES = [
    ("NBA", "ESPN public feeds", "Schedule, roster identity, availability, player game logs and final statistics",
     "Private integration; source availability varies"),
    ("NBA", "Kalshi / Polymarket Global", "Market discovery, quote and fee information; depth where available",
     "Private integrations; indicative references distinguished from verified depth"),
    ("NBA", "FanDuel / Novig via The Odds API", "Standard and alternate player-prop quotes",
     "Private integrations; credentials, plan and coverage required"),
    ("Valorant", "VLR", "Historical match, map, player and outcome data",
     "Private historical collection"),
    ("Valorant", "PrizePicks / supported board inputs", "Active player-prop snapshots",
     "Private collection / import workflow"),
    ("NBA season", "Historical datasets", "Season-average inputs and player histories",
     "Private research datasets; not a live market feed"),
]

STAT_ALIASES = {
    "NBA": {"PTS": "Points", "POINTS": "Points", "REB": "Rebounds",
            "REBOUNDS": "Rebounds", "AST": "Assists", "ASSISTS": "Assists",
            "3PM": "Made threes", "FG3M": "Made threes"},
    "Valorant": {"K": "Kills", "KILLS": "Kills", "FK": "First kills",
                 "FIRST KILLS": "First kills"},
}
SCOPES = {"NBA": {"full_game"}, "Valorant": {"map_1", "maps_1_2"}}


def market_key(row):
    """Identity includes scope and side; different outcomes never merge."""
    return tuple(row[k] for k in (
        "sport", "event_id", "player_id", "stat", "scope", "threshold", "side"))


def finite_number(value):
    number = float(value)
    if not isfinite(number):
        raise ValueError("Non-finite numeric input")
    return number


def normalize_quote(raw):
    sport = raw["sport"]
    stat = STAT_ALIASES.get(sport, {}).get(raw["metric"].strip().upper())
    side = raw["side"].strip().lower()
    scope = raw["scope"]
    threshold, price, fee = map(finite_number, (raw["line"], raw["price"], raw["fee"]))
    if not stat or scope not in SCOPES[sport] or side not in {"over", "under"}:
        raise ValueError("Unsupported sport, statistic, scope or outcome")
    if threshold < 0 or threshold % 1 != 0.5:
        raise ValueError("Demo accepts only nonnegative half-point thresholds")
    if not (0 < price < 1 and 0 <= fee and price + fee < 1):
        raise ValueError("Invalid fixed-payout price or fee")
    captured = datetime.fromisoformat(raw["captured_at"])
    start = datetime.fromisoformat(raw["event_start"])
    if captured.utcoffset() is None or start.utcoffset() is None or captured >= start:
        raise ValueError("Quote must have a timezone-aware pre-event timestamp")
    return {
        "sport": sport, "event_id": raw["event_id"], "player_id": raw["player_id"],
        "player": raw["player"], "stat": stat, "scope": scope, "threshold": threshold,
        "side": side, "source": raw["source"], "captured_at": raw["captured_at"],
        "event_start": raw["event_start"], "price": price, "fee": fee,
    }


def build_edge_rows(raw_quotes, forecasts):
    """Join synthetic quotes to independent forecasts at identical market identity."""
    by_key, seen, output = {}, set(), []
    for forecast in forecasts:
        key = market_key(forecast)
        p_over = finite_number(forecast["over_probability"])
        mean = finite_number(forecast["projection"])
        if key in by_key or not 0 <= p_over <= 1 or mean < 0:
            raise ValueError("Invalid or duplicate forecast")
        by_key[key] = (mean, p_over)
    for raw in raw_quotes:
        q = normalize_quote(raw)
        key = market_key(q)
        source_key = (key, q["source"])
        if source_key in seen:
            raise ValueError("Duplicate source quote")
        seen.add(source_key)
        if key not in by_key:
            raise ValueError("Quote has no matching forecast")
        mean, p_over = by_key[key]
        p = p_over if q["side"] == "over" else 1 - p_over
        break_even = q["price"] + q["fee"]
        stat_gap = mean - q["threshold"] if q["side"] == "over" else q["threshold"] - mean
        output.append({**q, "projection": mean, "stat_gap": stat_gap,
                       "projected_probability": p, "break_even": break_even,
                       "probability_gap": p - break_even,
                       "expected_net_per_contract": p - break_even})
    return output


def demo_inputs():
    """Fictional source snapshots and forecasts; no historical player data."""
    markets = [
        ("NBA", "nb-demo-01", "nba-a", "Player A", "PTS", "Points", "full_game", 24.5, "over", 26.2, .61, .55, .58),
        ("NBA", "nb-demo-01", "nba-b", "Player B", "REB", "Rebounds", "full_game", 8.5, "under", 7.9, .42, .57, .54),
        ("NBA", "nb-demo-02", "nba-c", "Player C", "AST", "Assists", "full_game", 6.5, "over", 7.1, .56, .49, .52),
        ("NBA", "nb-demo-02", "nba-d", "Player D", "3PM", "FG3M", "full_game", 2.5, "over", 2.7, .54, .54, .58),
        ("Valorant", "vl-demo-01", "vl-a", "Player E", "K", "Kills", "maps_1_2", 29.5, "over", 31.1, .62, .59, .56),
        ("Valorant", "vl-demo-01", "vl-b", "Player F", "FK", "First kills", "map_1", 3.5, "under", 3.2, .43, .55, .59),
    ]
    raw_quotes, forecasts = [], []
    for sport, event, player_id, player, metric_a, metric_b, scope, line, side, mean, p, price_a, price_b in markets:
        common = {"sport": sport, "event_id": event, "player_id": player_id,
                  "player": player, "scope": scope, "line": line, "side": side,
                  "captured_at": "2026-01-01T17:00:00+00:00", "event_start": "2026-01-01T19:00:00+00:00"}
        for source, metric, price, fee in (
            ("Fictional feed A", metric_a, price_a, .02),
            ("Fictional feed B", metric_b, price_b, .01),
        ):
            raw_quotes.append({**common, "source": source, "metric": metric, "price": price, "fee": fee})
        forecasts.append({"sport": sport, "event_id": event, "player_id": player_id,
                          "stat": STAT_ALIASES[sport][metric_a], "scope": scope,
                          "threshold": line, "side": side, "projection": mean, "over_probability": p})
    return raw_quotes, forecasts
