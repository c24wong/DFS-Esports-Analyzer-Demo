"""Prop Lens public portfolio: synthetic multi-sport collection and analytics."""
from pathlib import Path

import pandas as pd
import streamlit as st

from src.metrics import edge_bucket_report, overall_metrics, signal_report
from src.portfolio import CAPABILITIES, DATA_SOURCES, build_edge_rows, demo_inputs, normalize_quote
from src.research_demo import report

DATA_PATH = Path(__file__).parent / "sample_data" / "demo_predictions.csv"


@st.cache_data
def load_demo_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


st.set_page_config(page_title="Prop Lens — Sports & Esports Analytics", page_icon="📊", layout="wide")
st.title("Prop Lens — Sports & Esports Analytics")
st.caption("Public portfolio | Fictional data only. No live providers, private model parameters or real wagers.")
st.markdown("Multi-sport forecasting, data integration, market comparison and evidence-based model validation.")

raw_quotes, forecasts = demo_inputs()
edge = pd.DataFrame(build_edge_rows(raw_quotes, forecasts))
overview, collection, edge_board, research, data_tab = st.tabs(
    ["Platform overview", "Data collection", "Edge Board", "Model research", "Demo data"]
)

with overview:
    st.subheader("Sport and module coverage")
    st.caption("The table describes the private platform; the public app demonstrates only sanitized workflows.")
    st.dataframe(pd.DataFrame(CAPABILITIES, columns=["Sport", "Module", "Coverage", "Status"]),
                 use_container_width=True, hide_index=True)
    a, b, c = st.columns(3)
    a.metric("Sports demonstrated", edge["sport"].nunique())
    b.metric("Fictional forecast markets", len(forecasts))
    c.metric("Fictional source quotes", len(edge))
    st.info("NBA season research is a separate, unvalidated prototype. NFL season forecasting is planned, not implemented.")
    st.subheader("End-to-end workflow")
    st.markdown("**Collect → Normalize → Match identities → Forecast → Compare prices → Capture → Settle → Evaluate**")
    st.markdown("Each stage preserves scope, timestamps and data provenance. Coverage gaps and ambiguous records are flagged rather than fabricated.")

with collection:
    st.subheader("Data sources and collection")
    st.caption("Private platform integrations and inputs; availability and subscription access vary. No source is called by this demo.")
    st.dataframe(pd.DataFrame(DATA_SOURCES, columns=["Sport", "Source", "Data", "Status"]),
                 use_container_width=True, hide_index=True)
    st.subheader("Normalization and matching example")
    st.markdown("Fictional sources use different statistic labels. The sample maps them to canonical market identities before joining a separate forecast input.")
    sport = st.selectbox("Sport to inspect", ["NBA", "Valorant"], key="collection_sport")
    raw = pd.DataFrame([q for q in raw_quotes if q["sport"] == sport])
    canonical = pd.DataFrame([normalize_quote(q) for q in raw_quotes if q["sport"] == sport])
    st.write("Raw snapshots")
    st.dataframe(raw[["source", "player_id", "metric", "scope", "line", "side", "captured_at", "price", "fee"]],
                 use_container_width=True, hide_index=True)
    st.write("Normalized snapshots")
    st.dataframe(canonical[["source", "event_id", "player_id", "stat", "scope", "threshold", "side", "price", "fee"]],
                 use_container_width=True, hide_index=True)
    st.caption("Different scopes, thresholds or sides never merge. Invalid timestamps, duplicate source quotes and unmatched forecasts are rejected in the public example.")

with edge_board:
    st.subheader("Edge Board — fictional market comparison")
    st.markdown("The private platform compares an estimated outcome probability with a quote's fee-adjusted break-even probability. The demo uses a fixed one-unit payout with no pushes or liquidity assumptions.")
    sport = st.selectbox("Sport", ["NBA", "Valorant"], key="edge_sport")
    subset = edge[edge["sport"] == sport].copy()
    subset["Market"] = (subset["player"] + " | " + subset["stat"] + " | " +
                        subset["scope"] + " | " + subset["side"].str.title() + " " +
                        subset["threshold"].astype(str))
    market = st.selectbox("Fictional market", subset["Market"].unique(), key=f"market_{sport}")
    selected = subset[subset["Market"] == market]
    row = selected.iloc[0]
    a, b, c = st.columns(3)
    a.metric("Illustrative projection", f"{row['projection']:.1f}")
    b.metric("Directional stat gap", f"{row['stat_gap']:+.1f}")
    c.metric("Illustrative outcome probability", f"{row['projected_probability']:.1%}")
    display = selected[["source", "price", "fee", "break_even", "projected_probability", "probability_gap", "expected_net_per_contract"]].rename(columns={
        "source": "Fictional source", "price": "Quoted cost", "fee": "Fee",
        "break_even": "Break-even", "projected_probability": "Model probability",
        "probability_gap": "Probability gap", "expected_net_per_contract": "Hypothetical EV / unit payout",
    })
    st.dataframe(display.style.format({"Quoted cost": "{:.2f}", "Fee": "{:.2f}", "Break-even": "{:.1%}",
        "Model probability": "{:.1%}", "Probability gap": "{:+.1%}", "Hypothetical EV / unit payout": "{:+.3f}"}),
        use_container_width=True, hide_index=True)
    chart = display.set_index("Fictional source")[["Break-even", "Model probability"]]
    st.bar_chart(chart, y_label="Probability (0–1)")
    st.caption("Stat gap is a difference in projected units; probability gap is model probability minus fee-inclusive break-even. A positive illustrative gap is not evidence of a profitable model.")
    st.warning("Sample prices and probabilities are fictional. No real trade is recommended or placed.")

with research:
    st.subheader("Research and model improvement")
    st.markdown("Freeze forecasts before events, settle against later outcomes, compare matched cohorts, and score all eligible forecasts independently of simulated or actual execution.")
    st.markdown(report())
    st.divider()
    st.subheader("Legacy Valorant synthetic evaluation")
    data = load_demo_data()
    stat = st.selectbox("Statistic", sorted(data["stat"].unique()))
    cohort = data[data["stat"] == stat]
    metrics = overall_metrics(cohort)
    a, b, c, d = st.columns(4)
    a.metric("Settled predictions", f"{metrics['settled']:,}")
    b.metric("MAE", f"{metrics['mae']:.2f}")
    c.metric("Bias", f"{metrics['bias']:+.2f}")
    d.metric("Brier score", f"{metrics['brier']:.3f}")
    st.dataframe(signal_report(cohort).style.format({"hit_rate": "{:.1%}"}),
                 use_container_width=True, hide_index=True)
    buckets = edge_bucket_report(cohort)
    st.dataframe(buckets.style.format({"mae": "{:.2f}", "bias": "{:+.2f}", "hit_rate": "{:.1%}"}),
                 use_container_width=True, hide_index=True)
    st.caption("Numeric error is evaluated separately for each statistic; Brier score measures squared probability error, not calibration alone.")

with data_tab:
    st.subheader("Fictional source snapshots")
    st.dataframe(pd.DataFrame(raw_quotes), use_container_width=True, hide_index=True)
    st.download_button("Download fictional quote CSV", pd.DataFrame(raw_quotes).to_csv(index=False),
                       file_name="synthetic_quotes.csv", mime="text/csv")
    st.subheader("Independent illustrative forecast inputs")
    st.dataframe(pd.DataFrame(forecasts), use_container_width=True, hide_index=True)
    st.subheader("Legacy Valorant synthetic settled predictions")
    data = load_demo_data()
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button("Download synthetic settled predictions", data.to_csv(index=False),
                       file_name="demo_predictions.csv", mime="text/csv")
