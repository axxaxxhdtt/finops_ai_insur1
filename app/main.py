"""Interactive Streamlit dashboard for FinOps AI."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import plotly.express as px
import streamlit as st

from finops.data.relational import (
    load_tables, validate_relational_data, build_finance_model,
    build_transaction_model,
)
from finops.finance.kpis import calculate_kpis, aggregate_kpis
from finops.automation.controls import detect_exceptions


st.set_page_config(
    page_title="FinOps AI | Insurance Finance Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Liquid-glass inspired visual system: translucent surfaces, soft gradients,
# fine borders and restrained shadows. The app remains usable without CSS.
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root {
      --ink: #17243b;
      --muted: #64748b;
      --line: rgba(255,255,255,.72);
      --glass: rgba(255,255,255,.66);
      --glass-strong: rgba(255,255,255,.82);
      --blue: #4776d0;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp {
      background:
        radial-gradient(ellipse at 8% 2%, rgba(166,198,255,.42), transparent 34%),
        radial-gradient(ellipse at 92% 8%, rgba(213,190,255,.34), transparent 30%),
        radial-gradient(ellipse at 70% 88%, rgba(177,226,229,.30), transparent 34%),
        linear-gradient(145deg, #edf3fb 0%, #f5f7fc 48%, #edf2f8 100%);
      color: var(--ink);
    }
    [data-testid="stHeader"] { background: rgba(245,248,253,.42); }
    [data-testid="stSidebar"] {
      background: rgba(235,242,252,.60);
      border-right: 1px solid rgba(255,255,255,.78);
      backdrop-filter: blur(28px) saturate(170%);
      -webkit-backdrop-filter: blur(28px) saturate(170%);
    }
    [data-testid="stSidebar"] > div:first-child { background: transparent; }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1540px; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #17243b; letter-spacing: -.035em; }
    h1 { font-weight: 800; font-size: clamp(2rem, 3vw, 2.8rem); }
    h2 { font-weight: 750; }
    h3 { font-weight: 700; }
    p, label, .stCaption { color: #53647d; }
    [data-testid="stMetric"] {
      background: var(--glass);
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 18px 20px;
      box-shadow: 0 10px 30px rgba(40,64,105,.07), inset 0 1px 0 rgba(255,255,255,.9);
      backdrop-filter: blur(22px) saturate(165%);
      -webkit-backdrop-filter: blur(22px) saturate(165%);
    }
    [data-testid="stMetricLabel"] { color: #61728b; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #182b49; font-family: 'Manrope', sans-serif; font-weight: 800; }
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
      gap: 7px; background: rgba(255,255,255,.46); padding: 7px;
      border: 1px solid rgba(255,255,255,.8); border-radius: 18px;
      backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    }
    [data-testid="stTabs"] button[role="tab"] {
      border-radius: 12px; color: #61728b; padding: 9px 15px; font-weight: 600;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
      background: rgba(255,255,255,.92); color: #244b88;
      box-shadow: 0 3px 12px rgba(43,72,120,.10);
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
      background: var(--glass); border: 1px solid var(--line);
      border-radius: 20px; box-shadow: 0 10px 28px rgba(40,64,105,.055);
      backdrop-filter: blur(20px) saturate(150%);
      -webkit-backdrop-filter: blur(20px) saturate(150%);
    }
    .stButton button, .stDownloadButton button {
      border-radius: 12px; border: 1px solid rgba(255,255,255,.9);
      background: rgba(255,255,255,.72); color: #274c83;
      box-shadow: 0 4px 14px rgba(42,72,120,.07);
    }
    .stButton button:hover, .stDownloadButton button:hover {
      border-color: rgba(90,133,205,.55); background: rgba(255,255,255,.94);
      color: #183e78;
    }
    [data-baseweb="select"] > div, [data-testid="stDateInput"] input,
    [data-testid="stTextInput"] input {
      background: rgba(255,255,255,.72); border-radius: 12px;
      border-color: rgba(255,255,255,.9);
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
      border: 1px solid rgba(255,255,255,.8); border-radius: 14px; overflow: hidden;
    }
    [data-testid="stAlert"] { border-radius: 14px; }
    hr { border-color: rgba(130,151,183,.18); }
    .hero-kicker { color: #5575a8; font-size: .76rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }
    .hero-subtitle { color: #63748d; font-size: 1rem; margin-top: -.5rem; }
    .glass-note {
      background: rgba(255,255,255,.54); border: 1px solid rgba(255,255,255,.82);
      border-radius: 15px; padding: 12px 16px; color: #536782;
      backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    }
    .schema-card {
      background: rgba(255,255,255,.68); border: 1px solid rgba(255,255,255,.9);
      border-radius: 16px; padding: 15px 16px; min-height: 116px;
      box-shadow: 0 7px 20px rgba(40,64,105,.045);
    }
    .schema-name { font-family: 'Manrope', sans-serif; color: #1d3558; font-weight: 800; font-size: .98rem; }
    .schema-kind { color: #71819a; font-size: .76rem; margin-top: 3px; }
    .schema-key { color: #456aa5; font-size: .78rem; margin-top: 9px; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="hero-kicker">Insurance & Reinsurance · Finance Intelligence</div>', unsafe_allow_html=True)
st.title("FinOps AI")
st.markdown(
    '<div class="hero-subtitle">Intelligent Finance Operations & Transformation Platform</div>',
    unsafe_allow_html=True,
)
st.write("")
st.warning(
    "Synthetic portfolio data. EUR consolidation uses illustrative FX rates. "
    "KPI conventions are for demonstration, not statutory or actuarial reporting."
)

try:
    tables = load_tables(ROOT / "data" / "sample" / "relational")
    issues = validate_relational_data(tables)
    if issues:
        st.error(f"Relational data quality gate: {len(issues)} issue(s)")
        st.dataframe(pd.DataFrame(issues), use_container_width=True, hide_index=True)
        st.stop()
    base = build_finance_model(tables)
    transaction_base = build_transaction_model(tables)
except Exception as exc:
    st.error(f"Unable to load relational finance model: {exc}")
    st.stop()


# ---------------------------------------------------------------------------
# Global filters
# ---------------------------------------------------------------------------
st.sidebar.markdown("## Analysis workspace")
st.sidebar.caption("Portfolio scope and reporting period")
entities = st.sidebar.multiselect(
    "Legal entity", sorted(base["entity_name"].unique()),
    default=sorted(base["entity_name"].unique()),
)
regions = st.sidebar.multiselect(
    "Region", sorted(base["region"].unique()),
    default=sorted(base["region"].unique()),
)
lines = st.sidebar.multiselect(
    "Business line", sorted(base["business_line_name"].unique()),
    default=sorted(base["business_line_name"].unique()),
)

period_dim = tables["periods"].copy()
period_dim["period_start_date"] = pd.to_datetime(period_dim["period_start_date"], format="%d.%m.%Y")
period_dim["period_end_date"] = pd.to_datetime(period_dim["period_end_date"], format="%d.%m.%Y")
period_dim = period_dim.sort_values("period_start_date").reset_index(drop=True)
min_date = period_dim["period_start_date"].min().date()
max_date = period_dim["period_end_date"].max().date()
month_names = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}

st.sidebar.markdown("---")
st.sidebar.markdown("### Reporting date")
date_granularity = st.sidebar.radio(
    "Filter granularity", ["Día", "Mes", "Año"], horizontal=True, key="global_date_granularity"
)

if date_granularity == "Día":
    selected_dates = st.sidebar.date_input(
        "Exact date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="DD.MM.YYYY",
        key="global_exact_date_range",
    )
    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date = end_date = selected_dates
    selected_periods = period_dim.loc[
        (period_dim["period_start_date"].dt.date <= end_date)
        & (period_dim["period_end_date"].dt.date >= start_date),
        "period_id",
    ].tolist()
    date_caption = f"{start_date.strftime('%d.%m.%Y')} – {end_date.strftime('%d.%m.%Y')}"
    st.sidebar.caption("Exact day range. Monthly finance facts are selected when their reporting month overlaps this range; use Transaction explorer for genuinely daily movements.")
elif date_granularity == "Mes":
    month_dim = period_dim.copy()
    month_dim["month_label"] = month_dim["period_start_date"].apply(
        lambda d: f"{month_names[d.month]} {d.year}"
    )
    month_labels = month_dim["month_label"].tolist()
    month_cols = st.sidebar.columns(2)
    with month_cols[0]:
        month_from = st.selectbox("Desde", month_labels, index=0, key="global_month_from")
    with month_cols[1]:
        month_to = st.selectbox("Hasta", month_labels, index=len(month_labels) - 1, key="global_month_to")
    from_idx, to_idx = month_labels.index(month_from), month_labels.index(month_to)
    if from_idx > to_idx:
        st.sidebar.error("El mes inicial debe ser anterior o igual al mes final.")
        st.stop()
    selected_periods = month_dim.iloc[from_idx:to_idx + 1]["period_id"].tolist()
    start_date = month_dim.iloc[from_idx]["period_start_date"].date()
    end_date = month_dim.iloc[to_idx]["period_end_date"].date()
    date_caption = f"{month_from} – {month_to}"
    st.sidebar.caption("Selección por meses completos. Los nombres de los meses se muestran en texto.")
else:
    years = sorted(period_dim["period_start_date"].dt.year.unique().tolist())
    year_cols = st.sidebar.columns(2)
    with year_cols[0]:
        year_from = st.selectbox("Desde", years, index=0, key="global_year_from")
    with year_cols[1]:
        year_to = st.selectbox("Hasta", years, index=len(years) - 1, key="global_year_to")
    if year_from > year_to:
        st.sidebar.error("El año inicial debe ser anterior o igual al año final.")
        st.stop()
    selected_periods = period_dim.loc[
        period_dim["period_start_date"].dt.year.between(year_from, year_to), "period_id"
    ].tolist()
    start_date = pd.Timestamp(year=year_from, month=1, day=1).date()
    end_date = pd.Timestamp(year=year_to, month=12, day=31).date()
    date_caption = f"{year_from} – {year_to}"
    st.sidebar.caption("Selección por años naturales.")

st.sidebar.markdown("---")
threshold = st.sidebar.slider(
    "Variance control threshold", min_value=5, max_value=50,
    value=15, step=5, format="%d%",
) / 100
st.sidebar.caption("Consolidated monetary values are translated to EUR using synthetic period FX rates.")

filtered = base[
    base["entity_name"].isin(entities)
    & base["region"].isin(regions)
    & base["business_line_name"].isin(lines)
    & base["period_id"].isin(selected_periods)
].copy()
if filtered.empty:
    st.info("No records match the selected filters. Adjust the sidebar selections.")
    st.stop()

k = calculate_kpis(filtered)
totals = aggregate_kpis(filtered)


def eur(value):
    return f"€{value:,.0f}"


def pct(value):
    return f"{value:.1%}" if value is not None and pd.notna(value) else "N/A"


st.markdown(
    f'<div class="glass-note"> <b>Active scope</b> &nbsp; {len(filtered):,} fact records'
    f' &nbsp;·&nbsp; {filtered.entity_name.nunique()} entities'
    f' &nbsp;·&nbsp; {filtered.business_line_name.nunique()} business lines'
    f' &nbsp;·&nbsp; {filtered.reporting_period.nunique()} reporting periods'
    f' &nbsp;·&nbsp; <b>{date_caption}</b></div>',
    unsafe_allow_html=True,
)
st.write("")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Insurance revenue", eur(totals["insurance_revenue"]), f"{pct(totals['revenue_variance_pct'])} vs budget")
m2.metric("Claims ratio", pct(totals["claims_ratio"]))
m3.metric("Combined ratio", pct(totals["combined_ratio"]))
m4.metric("Underwriting result", eur(totals["underwriting_result"]), f"Margin {pct(totals['underwriting_margin'])}")
m5, m6, m7, m8 = st.columns(4)
m5.metric("Gross premiums", eur(totals["premiums"]))
m6.metric("Claims paid / incurred", pct(totals["paid_to_incurred_ratio"]))
m7.metric("Acquisition ratio", pct(totals["acquisition_ratio"]))
m8.metric("Operating expense ratio", pct(totals["operating_expense_ratio"]))

overview, performance, budget, controls, transactions_tab, data_tab = st.tabs(
    ["Overview", "Performance", "Budget analysis", "Controls & closing", "Transaction explorer", "Data model"]
)

with overview:
    left, right = st.columns(2)
    with left:
        st.subheader("Revenue and underwriting result by reporting month")
        trend = k.groupby(["period_end_date", "reporting_period"], as_index=False)[
            ["insurance_revenue_eur", "underwriting_result"]
        ].sum().sort_values("period_end_date")
        trend = trend.melt(
            id_vars=["period_end_date", "reporting_period"],
            var_name="metric", value_name="amount_eur",
        )
        fig = px.line(trend, x="reporting_period", y="amount_eur", color="metric", markers=True)
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.18)",
            margin=dict(l=12, r=12, t=25, b=12), legend_title_text="",
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Revenue by business line")
        mix = k.groupby("business_line_name", as_index=False)["insurance_revenue_eur"].sum()
        fig = px.pie(mix, names="business_line_name", values="insurance_revenue_eur", hole=0.58)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Performance by entity")
    entity_view = k.groupby("entity_name", as_index=False).agg(
        revenue_eur=("insurance_revenue_eur", "sum"),
        claims_eur=("claims_incurred_eur", "sum"),
        expenses_eur=("total_expenses", "sum"),
        underwriting_result_eur=("underwriting_result", "sum"),
    )
    fig = px.bar(
        entity_view, x="entity_name", y="revenue_eur",
        color="underwriting_result_eur",
        title="Insurance revenue (EUR), coloured by underwriting result",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.18)")
    st.plotly_chart(fig, use_container_width=True)

with performance:
    st.subheader("Insurance performance indicators")
    ratio_cols = [
        "claims_ratio", "acquisition_ratio", "operating_expense_ratio",
        "expense_ratio", "combined_ratio", "underwriting_margin",
        "paid_to_incurred_ratio", "reserve_to_incurred_ratio", "premium_to_revenue_ratio",
    ]
    choice = st.selectbox("Select KPI for trend analysis", ratio_cols, index=4)
    trend = k.groupby(["period_end_date", "reporting_period"], as_index=False).agg(
        revenue=("insurance_revenue_eur", "sum"),
        claims=("claims_incurred_eur", "sum"),
        paid=("claims_paid_eur", "sum"),
        acquisition=("acquisition_costs_eur", "sum"),
        opex=("operating_expenses_eur", "sum"),
        reserves=("technical_reserves_eur", "sum"),
        premiums=("premiums_eur", "sum"),
    ).sort_values("period_end_date")
    trend["claims_ratio"] = trend["claims"] / trend["revenue"]
    trend["acquisition_ratio"] = trend["acquisition"] / trend["revenue"]
    trend["operating_expense_ratio"] = trend["opex"] / trend["revenue"]
    trend["expense_ratio"] = (trend["acquisition"] + trend["opex"]) / trend["revenue"]
    trend["combined_ratio"] = (trend["claims"] + trend["acquisition"] + trend["opex"]) / trend["revenue"]
    trend["underwriting_margin"] = (trend["revenue"] - trend["claims"] - trend["acquisition"] - trend["opex"]) / trend["revenue"]
    trend["paid_to_incurred_ratio"] = trend["paid"] / trend["claims"]
    trend["reserve_to_incurred_ratio"] = trend["reserves"] / trend["claims"]
    trend["premium_to_revenue_ratio"] = trend["premiums"] / trend["revenue"]
    fig = px.line(
        trend, x="reporting_period", y=choice, markers=True,
        title=f"{choice.replace('_', ' ').title()} by reporting period",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.18)")
    st.plotly_chart(fig, use_container_width=True)
    line_view = k.groupby("business_line_name", as_index=False).agg(
        revenue_eur=("insurance_revenue_eur", "sum"),
        claims_eur=("claims_incurred_eur", "sum"),
        acquisition_eur=("acquisition_costs_eur", "sum"),
        opex_eur=("operating_expenses_eur", "sum"),
    )
    line_view["combined_ratio"] = (
        line_view["claims_eur"] + line_view["acquisition_eur"] + line_view["opex_eur"]
    ) / line_view["revenue_eur"]
    st.subheader("Combined ratio by business line")
    st.plotly_chart(
        px.bar(line_view, x="business_line_name", y="combined_ratio", text_auto=".1%"),
        use_container_width=True,
    )
    st.subheader("Detailed KPI records")
    display_cols = [
        "entity_name", "reporting_period_label", "business_line_name",
        "insurance_revenue_eur", "claims_incurred_eur", "claims_ratio",
        "expense_ratio", "combined_ratio", "underwriting_result", "underwriting_margin",
    ]
    st.dataframe(k[display_cols].round(4), use_container_width=True, hide_index=True)

with budget:
    st.subheader("Actual vs budget")
    budget_view = k.groupby("entity_name", as_index=False).agg(
        actual_revenue=("insurance_revenue_eur", "sum"),
        budget_revenue=("budget_revenue_eur", "sum"),
        actual_claims=("claims_incurred_eur", "sum"),
        budget_claims=("budget_claims_eur", "sum"),
    )
    budget_view["revenue_variance"] = budget_view["actual_revenue"] - budget_view["budget_revenue"]
    budget_view["revenue_variance_pct"] = (
        budget_view["revenue_variance"] / budget_view["budget_revenue"].replace(0, float("nan"))
    )
    fig = px.bar(
        budget_view.melt(
            "entity_name", value_vars=["actual_revenue", "budget_revenue"],
            var_name="scenario", value_name="amount_eur",
        ),
        x="entity_name", y="amount_eur", color="scenario", barmode="group",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.18)")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        budget_view.style.format({
            c: "€{:,.0f}" for c in [
                "actual_revenue", "budget_revenue", "actual_claims",
                "budget_claims", "revenue_variance",
            ]
        }).format({"revenue_variance_pct": "{:.1%}"}),
        use_container_width=True, hide_index=True,
    )
    st.subheader("Revenue variance by entity and business line")
    detail = k.groupby(["entity_name", "business_line_name"], as_index=False).agg(
        actual_revenue=("insurance_revenue_eur", "sum"),
        budget_revenue=("budget_revenue_eur", "sum"),
    )
    detail["revenue_variance"] = detail["actual_revenue"] - detail["budget_revenue"]
    detail["revenue_variance_pct"] = (
        detail["revenue_variance"] / detail["budget_revenue"].replace(0, float("nan"))
    )
    st.dataframe(
        detail.style.format({
            "actual_revenue": "€{:,.0f}", "budget_revenue": "€{:,.0f}",
            "revenue_variance": "€{:,.0f}", "revenue_variance_pct": "{:.1%}",
        }),
        use_container_width=True, hide_index=True,
    )

with controls:
    st.subheader("Automated finance controls")
    exceptions = detect_exceptions(filtered, threshold=threshold)
    c1, c2, c3 = st.columns(3)
    c1.metric("Detected exceptions", len(exceptions))
    c2.metric("High severity", int((exceptions["severity"] == "high").sum()) if not exceptions.empty else 0)
    c3.metric("Threshold", f"{threshold:.0%}")
    if exceptions.empty:
        st.success("No exceptions under the selected threshold and filters.")
    else:
        severity_filter = st.multiselect("Severity", ["high", "medium"], default=["high", "medium"])
        st.dataframe(
            exceptions[exceptions["severity"].isin(severity_filter)],
            use_container_width=True, hide_index=True,
        )
        st.download_button(
            "Download exceptions CSV", exceptions.to_csv(index=False),
            "finops_ai_exceptions.csv", "text/csv",
        )
    st.caption(
        "Controls are read-only. Exceptions require investigation and human approval; "
        "no journal entries or source records are changed."
    )

with transactions_tab:
    st.subheader("Transaction-level finance ledger")
    st.caption(
        "Synthetic posting-level data. Posting date drives the reporting period; "
        "document date is retained separately for audit and cut-off analysis."
    )
    tx_filtered = transaction_base[
        transaction_base["entity_name"].isin(entities)
        & transaction_base["region"].isin(regions)
        & transaction_base["business_line_name"].isin(lines)
        & transaction_base["period_id"].isin(selected_periods)
    ].copy()
    if tx_filtered.empty:
        st.info("No transactions match the global filters.")
    else:
        tx_min = min(tx_filtered["posting_date"].min(), tx_filtered["document_date"].min()).date()
        tx_max = max(tx_filtered["posting_date"].max(), tx_filtered["document_date"].max()).date()
        date_filters = st.columns(2)
        with date_filters[0]:
            st.markdown("**Posting date**")
            posting_range = st.date_input(
                "From – to", value=(tx_filtered["posting_date"].min().date(), tx_filtered["posting_date"].max().date()),
                min_value=tx_min, max_value=tx_max, format="DD.MM.YYYY", key="txn_post_range",
            )
        with date_filters[1]:
            st.markdown("**Document date**")
            document_range = st.date_input(
                "From – to", value=(tx_filtered["document_date"].min().date(), tx_filtered["document_date"].max().date()),
                min_value=tx_min, max_value=tx_max, format="DD.MM.YYYY", key="txn_doc_range",
            )
        metric_options = ["All"] + sorted(tx_filtered["financial_metric"].unique().tolist())
        source_options = ["All"] + sorted(tx_filtered["source_system"].unique().tolist())
        filter_cols = st.columns(2)
        with filter_cols[0]:
            selected_metric = st.selectbox("Financial measure", metric_options, key="txn_metric")
        with filter_cols[1]:
            selected_source = st.selectbox("Source system", source_options, key="txn_source")

        def date_bounds(value, fallback_min, fallback_max):
            if isinstance(value, (tuple, list)) and len(value) == 2:
                return pd.Timestamp(value[0]), pd.Timestamp(value[1])
            if isinstance(value, (tuple, list)) and len(value) == 1:
                return pd.Timestamp(value[0]), pd.Timestamp(fallback_max)
            return pd.Timestamp(fallback_min), pd.Timestamp(fallback_max)

        posting_from, posting_to = date_bounds(
            posting_range, tx_filtered["posting_date"].min().date(), tx_filtered["posting_date"].max().date()
        )
        document_from, document_to = date_bounds(
            document_range, tx_filtered["document_date"].min().date(), tx_filtered["document_date"].max().date()
        )
        if posting_from > posting_to or document_from > document_to:
            st.error("The start date must be on or before the end date.")
            st.stop()
        tx_filtered = tx_filtered[
            tx_filtered["posting_date"].between(posting_from, posting_to)
            & tx_filtered["document_date"].between(document_from, document_to)
        ]
        if selected_metric != "All":
            tx_filtered = tx_filtered[tx_filtered["financial_metric"] == selected_metric]
        if selected_source != "All":
            tx_filtered = tx_filtered[tx_filtered["source_system"] == selected_source]
        t1, t2, t3 = st.columns(3)
        t1.metric("Transactions", f"{len(tx_filtered):,}")
        t2.metric("Selected line amount (non-additive)", eur(tx_filtered["amount_eur"].sum()))
        t3.metric("Net debit / credit", eur(tx_filtered["signed_amount_eur"].sum()))
        if tx_filtered.empty:
            st.info("No transactions match the selected detail filters.")
        else:
            daily = tx_filtered.groupby("posting_date", as_index=False)["amount_eur"].sum().sort_values("posting_date")
            daily["posting_date_label"] = daily["posting_date"].dt.strftime("%d.%m.%Y")
            fig = px.bar(daily, x="posting_date_label", y="amount_eur", title="Gross postings by posting date")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.18)")
            st.plotly_chart(fig, use_container_width=True)
            metric_summary = tx_filtered.groupby("financial_metric", as_index=False).agg(
                transaction_count=("transaction_id", "count"),
                amount_eur=("amount_eur", "sum"),
            )
            st.dataframe(metric_summary, use_container_width=True, hide_index=True)
            display_tx = tx_filtered.copy()
            for date_col in ["posting_date", "document_date"]:
                display_tx[date_col] = display_tx[date_col].dt.strftime("%d.%m.%Y")
            columns = [
                "transaction_id", "source_document_id", "line_item", "posting_date",
                "document_date", "entity_name", "business_line_name", "period_id",
                "financial_metric", "gl_account", "account_description", "dr_cr",
                "amount_local", "currency", "amount_eur", "source_system", "journal_status",
            ]
            st.dataframe(display_tx[columns], use_container_width=True, hide_index=True)
            st.download_button(
                "Download transaction detail", display_tx[columns].to_csv(index=False),
                "finops_ai_transactions.csv", "text/csv",
            )
    st.caption(
        "Amounts are positive gross line values; D/C indicates debit or credit. "
        "Signed amount is debit-positive and credit-negative. Illustrative subledger-style records, not a balanced general ledger."
    )

with data_tab:
    st.subheader("Relational data architecture")
    st.markdown(
        '<div class="glass-note">A relational model connects master data, monthly financial facts, '
        'exchange rates and posting-level transactions. Primary keys identify records; foreign keys '
        'preserve referential integrity.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    table_specs = [
        ("entities", "Master data", "entity_id", "Legal entities, region and functional currency."),
        ("business_lines", "Master data", "business_line_id", "Insurance business-line dimension."),
        ("periods", "Calendar", "period_id", "Monthly reporting periods and date boundaries."),
        ("actuals", "Financial fact", "actual_id", "Monthly actual financial amounts by entity and business line."),
        ("budgets", "Financial fact", "budget_id", "Monthly budget amounts at the same fact grain as actuals."),
        ("fx_rates", "Reference data", "fx_rate_id", "Period-specific currency conversion rates to EUR."),
        ("transactions", "Transaction fact", "transaction_id", "Posting-level movements linked back to monthly actuals."),
    ]
    counts = {name: len(frame) for name, frame in tables.items()}
    cols = st.columns(4)
    for idx, (name, kind, key, description) in enumerate(table_specs):
        with cols[idx % 4]:
            st.markdown(
                f'<div class="schema-card"><div class="schema-name">{name}.csv</div>'
                f'<div class="schema-kind">{kind} · {counts[name]:,} records</div>'
                f'<div class="schema-key">PK · {key}</div>'
                f'<div class="schema-kind">{description}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    st.subheader("Entity relationship diagram")
    relationship_diagram = """
    digraph FinOpsModel {
      graph [rankdir=LR, bgcolor="transparent", pad="0.25", nodesep="0.45", ranksep="0.7", splines=ortho];
      node [shape=box, style="rounded,filled", fillcolor="#ffffff", color="#a9bfdf", fontname="Arial", fontsize=10, margin="0.16,0.10"];
      edge [color="#7696c5", penwidth=1.35, arrowsize=0.7, fontname="Arial", fontsize=8];
      entities [label="ENTITIES\\nPK entity_id"];
      business_lines [label="BUSINESS LINES\\nPK business_line_id"];
      periods [label="REPORTING PERIODS\\nPK period_id"];
      actuals [label="ACTUALS\\nPK actual_id\\nUnique: entity + period + line", fillcolor="#e8f0ff"];
      budgets [label="BUDGETS\\nPK budget_id\\nUnique: entity + period + line", fillcolor="#e8f0ff"];
      fx_rates [label="FX RATES\\nPK fx_rate_id\\nUnique: period + currency"];
      transactions [label="TRANSACTIONS\\nPK transaction_id\\nFK actual_id", fillcolor="#e6f6f1"];
      entities -> actuals [label="1 : N"];
      entities -> budgets [label="1 : N"];
      entities -> transactions [label="1 : N"];
      business_lines -> actuals [label="1 : N"];
      business_lines -> budgets [label="1 : N"];
      business_lines -> transactions [label="1 : N"];
      periods -> actuals [label="1 : N"];
      periods -> budgets [label="1 : N"];
      periods -> fx_rates [label="1 : N"];
      periods -> transactions [label="1 : N"];
      actuals -> transactions [label="1 : N"];
    }
    """
    st.graphviz_chart(relationship_diagram, use_container_width=True)
    st.caption(
        "The actuals and budgets tables share the unique grain entity + reporting period + business line. "
        "Each transaction references its corresponding actuals record through actual_id."
    )
    st.subheader("Table dictionary")
    for name, kind, key, description in table_specs:
        with st.expander(f"{name}.csv  ·  {counts[name]:,} records"):
            frame = tables[name]
            key_cols = [key]
            fk_map = {
                "actuals": ["entity_id", "period_id", "business_line_id"],
                "budgets": ["entity_id", "period_id", "business_line_id"],
                "fx_rates": ["period_id"],
                "transactions": ["entity_id", "period_id", "business_line_id", "actual_id"],
            }
            columns_info = []
            for column in frame.columns:
                role = "PK" if column in key_cols else ("FK" if column in fk_map.get(name, []) else "Attribute")
                columns_info.append({
                    "Field": column,
                    "Role": role,
                    "Data type": str(frame[column].dtype),
                    "Example": str(frame[column].dropna().iloc[0]) if not frame[column].dropna().empty else "—",
                })
            st.caption(description)
            st.dataframe(pd.DataFrame(columns_info), use_container_width=True, hide_index=True)
    st.subheader("Filtered monthly finance fact")
    display_model = k.copy()
    for date_col in ["period_start_date", "period_end_date"]:
        display_model[date_col] = display_model[date_col].dt.strftime("%d.%m.%Y")
    st.dataframe(display_model, use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered finance model", display_model.to_csv(index=False),
        "finops_ai_filtered_model.csv", "text/csv",
    )

st.caption(
    "All figures are synthetic. Combined ratio = (claims incurred + acquisition costs + operating expenses) "
    "/ insurance revenue in this prototype. Not a universal statutory or actuarial definition."
)
