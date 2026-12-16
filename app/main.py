"""Interactive Streamlit dashboard for FinOps AI."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from finops.data.relational import (
    load_tables,
    validate_relational_data,
    build_finance_model,
    build_transaction_model,
    build_daily_budget_model,
    build_balance_snapshot_model,
)
from finops.finance.kpis import calculate_kpis, aggregate_kpis
from finops.automation.controls import detect_exceptions

st.set_page_config(
    page_title="FinOps AI | Insurance Finance Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Liquid-glass inspired visual system: translucent surfaces, soft borders,
# restrained gradients and high-contrast typography.
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
      --fg: #eef4ff;
      --muted: #a9b8ce;
      --glass: rgba(255,255,255,.075);
      --glass-strong: rgba(255,255,255,.115);
      --stroke: rgba(255,255,255,.16);
      --accent: #9dc8ff;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp {
      background:
        radial-gradient(ellipse at 8% 2%, rgba(68,122,190,.25), transparent 34%),
        radial-gradient(ellipse at 92% 8%, rgba(119,94,190,.20), transparent 32%),
        linear-gradient(145deg, #081321 0%, #101d31 48%, #0b1423 100%);
      color: var(--fg);
    }
    [data-testid="stHeader"] { background: rgba(8,19,33,.52); backdrop-filter: blur(18px); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg, rgba(20,36,57,.88), rgba(11,23,39,.88));
      border-right: 1px solid var(--stroke);
      backdrop-filter: blur(24px);
    }
    [data-testid="stSidebar"] > div:first-child { background: transparent; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1600px; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; letter-spacing: -.035em; color: #f4f8ff; }
    h1 { font-weight: 800 !important; }
    h2, h3 { font-weight: 700 !important; }
    p, label, [data-testid="stMarkdownContainer"] { color: #dce7f7; }
    [data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; }
    [data-testid="stMetric"] {
      background: linear-gradient(145deg, rgba(255,255,255,.12), rgba(255,255,255,.045));
      border: 1px solid var(--stroke);
      border-radius: 20px;
      padding: 18px 20px;
      backdrop-filter: blur(22px);
      box-shadow: 0 12px 34px rgba(0,0,0,.16), inset 0 1px 0 rgba(255,255,255,.12);
      min-height: 112px;
    }
    [data-testid="stMetricLabel"] { color: #b7c8df !important; font-size: .82rem; }
    [data-testid="stMetricValue"] { color: #f7fbff !important; font-family: 'Manrope', sans-serif; }
    [data-testid="stTabs"] [role="tablist"] {
      gap: 7px; background: rgba(255,255,255,.045); padding: 7px;
      border: 1px solid var(--stroke); border-radius: 18px;
      backdrop-filter: blur(18px);
    }
    [data-testid="stTabs"] button[role="tab"] {
      border-radius: 12px; color: #b9c9de; padding: 9px 15px;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
      background: linear-gradient(135deg, rgba(154,199,255,.24), rgba(174,157,255,.18));
      color: #fff; border: 1px solid rgba(190,218,255,.25);
    }
    [data-testid="stSelectbox"] > div > div, [data-testid="stMultiSelect"] > div > div,
    [data-testid="stDateInput"] > div > div, [data-testid="stTextInput"] > div > div {
      background: rgba(255,255,255,.075); border: 1px solid rgba(255,255,255,.17);
      border-radius: 13px; color: #f4f8ff;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] { padding-top: 8px; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
      border: 1px solid var(--stroke); border-radius: 16px; overflow: hidden;
      background: rgba(255,255,255,.045);
    }
    [data-testid="stPlotlyChart"] {
      background: linear-gradient(145deg, rgba(255,255,255,.075), rgba(255,255,255,.025));
      border: 1px solid var(--stroke); border-radius: 20px;
      padding: 10px 10px 2px; backdrop-filter: blur(16px);
    }
    .hero {
      padding: 27px 30px; border-radius: 26px; margin: 0 0 22px;
      background: linear-gradient(115deg, rgba(105,157,219,.20), rgba(153,139,220,.13) 58%, rgba(255,255,255,.055));
      border: 1px solid rgba(213,231,255,.20); backdrop-filter: blur(26px);
      box-shadow: 0 18px 48px rgba(0,0,0,.20), inset 0 1px 0 rgba(255,255,255,.16);
    }
    .hero-kicker { color: #b9d8ff; text-transform: uppercase; letter-spacing: .16em; font-size: .72rem; font-weight: 700; }
    .hero-title { font-family: 'Manrope', sans-serif; font-size: clamp(2rem,4vw,3rem); font-weight: 800; letter-spacing: -.055em; color: #fff; margin: 5px 0 4px; }
    .hero-sub { color: #c4d2e6; font-size: 1rem; }
    .section-note { color: #aebed3; font-size: .88rem; margin-top: -.3rem; }
    .model-card {
      background: linear-gradient(145deg, rgba(255,255,255,.105), rgba(255,255,255,.035));
      border: 1px solid var(--stroke); border-radius: 18px; padding: 17px 18px;
      min-height: 132px; box-shadow: inset 0 1px 0 rgba(255,255,255,.10);
      backdrop-filter: blur(18px);
    }
    .model-name { color: #f4f8ff; font-weight: 700; font-size: 1rem; }
    .model-meta { color: #aebed3; font-size: .78rem; margin-top: 5px; }
    .model-key { color: #9dc8ff; font-size: .78rem; margin-top: 10px; }
    .stButton button, .stDownloadButton button {
      border-radius: 13px; border: 1px solid rgba(192,219,255,.25);
      background: linear-gradient(135deg, rgba(125,174,232,.24), rgba(160,144,220,.18));
      color: #f7fbff; transition: all .2s ease;
    }
    .stButton button:hover, .stDownloadButton button:hover {
      border-color: rgba(205,229,255,.55); background: rgba(157,200,255,.25);
    }
    [data-testid="stAlert"] { border-radius: 15px; backdrop-filter: blur(14px); }
    hr { border-color: rgba(255,255,255,.12); }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">Insurance &amp; Reinsurance · Finance Intelligence</div>
      <div class="hero-title">FinOps AI</div>
      <div class="hero-sub">Intelligent Finance Operations &amp; Transformation Platform</div>
    </div>
    """,
    unsafe_allow_html=True,
)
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
    daily_budget_base = build_daily_budget_model(tables)
    balance_snapshot_base = build_balance_snapshot_model(tables)
except Exception as exc:
    st.error(f"Unable to load relational finance model: {exc}")
    st.stop()

# Global filters
st.sidebar.markdown("## Analysis workspace")
st.sidebar.caption("Filter the portfolio and reporting window.")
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
period_dim = period_dim.sort_values("period_start_date")
min_date = min(period_dim["period_start_date"].min(), transaction_base["posting_date"].min()).date()
max_date = max(period_dim["period_end_date"].max(), transaction_base["posting_date"].max()).date()
st.sidebar.markdown("### Reporting dates")
selected_range = st.sidebar.date_input(
    "Exact date range",
    value=(period_dim["period_start_date"].min().date(), period_dim["period_end_date"].max().date()),
    min_value=min_date,
    max_value=max_date,
    format="DD/MM/YYYY",
    key="global_date_range",
)
if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
    start_date, end_date = selected_range
elif isinstance(selected_range, (tuple, list)) and len(selected_range) == 1:
    start_date = end_date = selected_range[0]
else:
    start_date = end_date = selected_range
if start_date > end_date:
    st.sidebar.error("The start date must be on or before the end date.")
    st.stop()
granularity = st.sidebar.selectbox(
    "Time aggregation",
    ["Day", "Month", "Year"],
    index=1,
    help="Controls the time grouping of transaction trends. Financial actuals are available at monthly grain.",
)
st.sidebar.caption("Daily actuals use dated postings. Budget phasing is an illustrative estimate; reserves use month-end snapshots.")
st.sidebar.caption("EUR consolidation uses the synthetic period FX table.")
threshold = st.sidebar.slider(
    "Variance control threshold", min_value=5, max_value=50, value=15, step=5, format="%d%%"
) / 100

# Monthly fact records are selected when their reporting interval overlaps the exact date range.
selected_periods = period_dim.loc[
    (period_dim["period_start_date"].dt.date <= end_date)
    & (period_dim["period_end_date"].dt.date >= start_date),
    "period_id",
].tolist()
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

# Daily flow results are derived from posting-level data for the exact date window.
daily_tx = transaction_base[
    transaction_base["entity_name"].isin(entities)
    & transaction_base["region"].isin(regions)
    & transaction_base["business_line_name"].isin(lines)
    & transaction_base["posting_date"].dt.date.between(start_date, end_date)
].copy()
daily_budget = daily_budget_base[
    daily_budget_base["entity_name"].isin(entities)
    & daily_budget_base["region"].isin(regions)
    & daily_budget_base["business_line_name"].isin(lines)
    & daily_budget_base["phasing_date"].dt.date.between(start_date, end_date)
].copy()

def flow(metric):
    return float(daily_tx.loc[daily_tx["financial_metric"] == metric, "amount_eur"].sum())

revenue = flow("insurance_revenue")
premiums = flow("premiums")
claims = flow("claims_incurred")
paid = flow("claims_paid")
acquisition = flow("acquisition_costs")
opex = flow("operating_expenses")
budget_revenue = float(daily_budget["budget_revenue_eur"].sum())
budget_claims = float(daily_budget["budget_claims_eur"].sum())
snapshot_scope = balance_snapshot_base[
    balance_snapshot_base["entity_name"].isin(entities)
    & balance_snapshot_base["region"].isin(regions)
    & balance_snapshot_base["business_line_name"].isin(lines)
    & (balance_snapshot_base["snapshot_date"].dt.date <= end_date)
].sort_values("snapshot_date")
latest_snapshots = snapshot_scope.groupby(["entity_id", "business_line_id"], as_index=False).tail(1)
reserves = float(latest_snapshots["amount_eur"].sum()) if not latest_snapshots.empty else None
expenses = acquisition + opex
underwriting = revenue - claims - expenses
totals = {
    "insurance_revenue": revenue, "premiums": premiums, "claims_incurred": claims,
    "claims_paid": paid, "claims_ratio": claims / revenue if revenue else None,
    "acquisition_ratio": acquisition / revenue if revenue else None,
    "operating_expense_ratio": opex / revenue if revenue else None,
    "expense_ratio": expenses / revenue if revenue else None,
    "combined_ratio": (claims + expenses) / revenue if revenue else None,
    "underwriting_result": underwriting, "underwriting_margin": underwriting / revenue if revenue else None,
    "paid_to_incurred_ratio": paid / claims if claims else None,
    "reserve_to_incurred_ratio": reserves / claims if reserves is not None and claims else None,
    "revenue_variance": revenue - budget_revenue,
    "revenue_variance_pct": (revenue - budget_revenue) / budget_revenue if budget_revenue else None,
    "claims_variance": claims - budget_claims,
    "claims_variance_pct": (claims - budget_claims) / budget_claims if budget_claims else None,
}


def eur(value):
    return f"€{value:,.0f}"


def pct(value):
    return f"{value:.1%}" if value is not None and pd.notna(value) else "N/A"


def month_name(value):
    months_es = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    stamp = pd.Timestamp(value)
    return f"{months_es[stamp.month - 1]} {stamp.year}"


st.caption(
    f"Daily reporting window: {start_date.strftime('%d.%m.%Y')} – {end_date.strftime('%d.%m.%Y')} · "
    f"{len(daily_tx):,} postings · {daily_tx.entity_name.nunique()} entities · "
    f"{daily_tx.business_line_name.nunique()} business lines"
)
st.caption("Headline flow KPIs use postings within the exact date range. Budget variance uses equal calendar-day phasing (estimate). Technical reserves use the latest available month-end snapshot on or before the end date.")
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

overview, performance, budget, daily_performance, controls, transactions_tab, data_tab = st.tabs(
    ["Overview", "Performance", "Budget analysis", "Daily performance", "Controls & closing", "Transaction explorer", "Data model"]
)

with overview:
    left, right = st.columns(2)
    with left:
        st.caption("Monthly view: each displayed month uses the complete monthly actuals for periods overlapping the global date window.")
        st.subheader("Revenue and underwriting result by reporting month")
        trend = k.groupby(["period_end_date", "reporting_period"], as_index=False)[
            ["insurance_revenue_eur", "underwriting_result"]
        ].sum().sort_values("period_end_date")
        trend = trend.melt(
            id_vars=["period_end_date", "reporting_period"],
            var_name="metric", value_name="amount_eur",
        )
        trend["period_label"] = trend["period_end_date"].map(month_name)
        fig = px.line(trend, x="period_label", y="amount_eur", color="metric", markers=True)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Revenue by business line")
        mix = k.groupby("business_line_name", as_index=False)["insurance_revenue_eur"].sum()
        fig = px.pie(mix, names="business_line_name", values="insurance_revenue_eur", hole=0.58)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Performance by entity")
    entity_view = k.groupby("entity_name", as_index=False).agg(
        revenue_eur=("insurance_revenue_eur", "sum"),
        claims_eur=("claims_incurred_eur", "sum"),
        expenses_eur=("total_expenses", "sum"),
        underwriting_result_eur=("underwriting_result", "sum"),
    )
    fig = px.bar(
        entity_view, x="entity_name", y="revenue_eur", color="underwriting_result_eur",
        title="Insurance revenue (EUR), coloured by underwriting result",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
    st.plotly_chart(fig, use_container_width=True)

with performance:
    st.subheader("Insurance performance indicators")
    st.caption("Monthly reporting view. Exact date-range flow KPIs are shown in the Daily performance tab.")
    ratio_cols = [
        "claims_ratio", "acquisition_ratio", "operating_expense_ratio", "expense_ratio",
        "combined_ratio", "underwriting_margin", "paid_to_incurred_ratio",
        "reserve_to_incurred_ratio", "premium_to_revenue_ratio",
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
    trend["period_label"] = trend["period_end_date"].map(month_name)
    fig = px.line(trend, x="period_label", y=choice, markers=True, title=f"{choice.replace('_', ' ').title()} by reporting period")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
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
    fig = px.bar(line_view, x="business_line_name", y="combined_ratio", text_auto=".1%")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Detailed KPI records")
    display_cols = [
        "entity_name", "reporting_period_label", "business_line_name",
        "insurance_revenue_eur", "claims_incurred_eur", "claims_ratio",
        "expense_ratio", "combined_ratio", "underwriting_result", "underwriting_margin",
    ]
    st.dataframe(k[display_cols].round(4), use_container_width=True, hide_index=True)

with budget:
    st.subheader("Monthly actual vs budget")
    st.caption("This view compares complete monthly actuals and budgets for selected reporting months. For a partial date range, use Daily performance for dated actual postings and phased daily budget estimates.")
    budget_view = k.groupby("entity_name", as_index=False).agg(
        actual_revenue=("insurance_revenue_eur", "sum"),
        budget_revenue=("budget_revenue_eur", "sum"),
        actual_claims=("claims_incurred_eur", "sum"),
        budget_claims=("budget_claims_eur", "sum"),
    )
    budget_view["revenue_variance"] = budget_view["actual_revenue"] - budget_view["budget_revenue"]
    budget_view["revenue_variance_pct"] = budget_view["revenue_variance"] / budget_view["budget_revenue"].replace(0, float("nan"))
    fig = px.bar(
        budget_view.melt("entity_name", value_vars=["actual_revenue", "budget_revenue"], var_name="scenario", value_name="amount_eur"),
        x="entity_name", y="amount_eur", color="scenario", barmode="group",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        budget_view.style.format({
            c: "€{:,.0f}" for c in ["actual_revenue", "budget_revenue", "actual_claims", "budget_claims", "revenue_variance"]
        }).format({"revenue_variance_pct": "{:.1%}"}),
        use_container_width=True, hide_index=True,
    )
    st.subheader("Revenue variance by entity and business line")
    detail = k.groupby(["entity_name", "business_line_name"], as_index=False).agg(
        actual_revenue=("insurance_revenue_eur", "sum"),
        budget_revenue=("budget_revenue_eur", "sum"),
    )
    detail["revenue_variance"] = detail["actual_revenue"] - detail["budget_revenue"]
    detail["revenue_variance_pct"] = detail["revenue_variance"] / detail["budget_revenue"].replace(0, float("nan"))
    st.dataframe(
        detail.style.format({
            "actual_revenue": "€{:,.0f}", "budget_revenue": "€{:,.0f}",
            "revenue_variance": "€{:,.0f}", "revenue_variance_pct": "{:.1%}",
        }),
        use_container_width=True, hide_index=True,
    )

with daily_performance:
    st.subheader("Daily financial performance")
    st.caption("Flow measures are aggregated from posting dates. Budget values are equally phased across calendar days and are estimates, not an approved daily budget.")
    daily_flow = daily_tx[daily_tx["financial_metric"].isin([
        "insurance_revenue", "claims_incurred", "claims_paid",
        "acquisition_costs", "operating_expenses", "premiums",
    ])].copy()

    def reporting_bucket(date_series):
        dates = pd.to_datetime(date_series)
        if granularity == "Day":
            return dates.dt.strftime("%d.%m.%Y")
        if granularity == "Month":
            return dates.map(month_name)
        return dates.dt.strftime("%Y")

    daily_flow["time_bucket"] = reporting_bucket(daily_flow["posting_date"])
    daily_series = daily_flow.pivot_table(
        index="time_bucket", columns="financial_metric", values="amount_eur", aggfunc="sum", fill_value=0
    ).reset_index()
    if not daily_series.empty:
        plot_cols = [c for c in ["insurance_revenue", "claims_incurred", "claims_paid"] if c in daily_series]
        daily_long = daily_series.melt(id_vars="time_bucket", value_vars=plot_cols, var_name="measure", value_name="amount_eur")
        fig = px.line(daily_long, x="time_bucket", y="amount_eur", color="measure", markers=True, title=f"Posted financial flows by {granularity.lower()}")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
        st.plotly_chart(fig, use_container_width=True)
    daily_budget["time_bucket"] = reporting_bucket(daily_budget["phasing_date"])
    daily_actual = daily_tx[daily_tx["financial_metric"] == "insurance_revenue"].copy()
    daily_actual["time_bucket"] = reporting_bucket(daily_actual["posting_date"])
    budget_by_bucket = daily_budget.groupby("time_bucket", as_index=False)["budget_revenue_eur"].sum()
    actual_by_bucket = daily_actual.groupby("time_bucket", as_index=False)["amount_eur"].sum()
    daily_compare = budget_by_bucket.merge(actual_by_bucket, on="time_bucket", how="outer")
    if not daily_compare.empty:
        daily_compare[["budget_revenue_eur", "amount_eur"]] = daily_compare[["budget_revenue_eur", "amount_eur"]].fillna(0)
        daily_compare = daily_compare.rename(columns={"budget_revenue_eur": "phased_budget_eur", "amount_eur": "actual_revenue_eur"})
        st.subheader(f"Revenue: actuals vs phased budget by {granularity.lower()}")
        fig = px.bar(daily_compare, x="time_bucket", y=["actual_revenue_eur", "phased_budget_eur"], barmode="group")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Balance sheet snapshot")
    st.caption("Technical reserves are a point-in-time balance. The dashboard shows the latest month-end snapshot available on or before the selected end date; snapshots are never summed across dates.")
    if latest_snapshots.empty:
        st.info("No balance snapshot is available on or before the selected end date.")
    else:
        snapshot_view = latest_snapshots[["entity_name", "business_line_name", "snapshot_date", "amount_local", "currency", "amount_eur"]].copy()
        snapshot_view["snapshot_date"] = snapshot_view["snapshot_date"].dt.strftime("%d.%m.%Y")
        st.dataframe(snapshot_view, use_container_width=True, hide_index=True)
    if not daily_flow.empty:
        st.subheader("Daily flow detail")
        st.dataframe(daily_series, use_container_width=True, hide_index=True)
    st.caption("Synthetic posting dates and daily budget phasing are designed for portfolio demonstration. They are not sourced from a production ledger or approved budget calendar.")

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
        st.dataframe(exceptions[exceptions["severity"].isin(severity_filter)], use_container_width=True, hide_index=True)
        st.download_button("Download exceptions CSV", exceptions.to_csv(index=False), "finops_ai_exceptions.csv", "text/csv")
    st.caption("Controls run on monthly fact records for every reporting month overlapping the selected date range. For exact daily financial performance, use the Daily performance tab. Controls are read-only; no journal entries or source records are changed.")

with transactions_tab:
    st.subheader("Transaction-level finance ledger")
    st.markdown('<div class="section-note">Exact posting and document date filters. Use the calendar to select any start and end date.</div>', unsafe_allow_html=True)
    tx_filtered = transaction_base[
        transaction_base["entity_name"].isin(entities)
        & transaction_base["region"].isin(regions)
        & transaction_base["business_line_name"].isin(lines)
        & transaction_base["period_id"].isin(selected_periods)
        & transaction_base["posting_date"].dt.date.between(start_date, end_date)
    ].copy()
    if tx_filtered.empty:
        st.info("No transactions match the global filters.")
    else:
        min_post, max_post = transaction_base["posting_date"].min().date(), transaction_base["posting_date"].max().date()
        min_doc, max_doc = transaction_base["document_date"].min().date(), transaction_base["document_date"].max().date()
        date_filters = st.columns(2)
        with date_filters[0]:
            st.markdown("**Posting date**")
            posting_range = st.date_input(
                "Posting date range", value=(min_post, max_post),
                min_value=min_post, max_value=max_post, format="DD/MM/YYYY", key="txn_post_range",
            )
        with date_filters[1]:
            st.markdown("**Document date**")
            document_range = st.date_input(
                "Document date range", value=(min_doc, max_doc),
                min_value=min_doc, max_value=max_doc, format="DD/MM/YYYY", key="txn_doc_range",
            )
        def unpack_range(value):
            if isinstance(value, (tuple, list)) and len(value) == 2:
                return value[0], value[1]
            if isinstance(value, (tuple, list)) and len(value) == 1:
                return value[0], value[0]
            return value, value
        posting_from, posting_to = unpack_range(posting_range)
        document_from, document_to = unpack_range(document_range)
        metric_options = ["All"] + sorted(tx_filtered["financial_metric"].unique().tolist())
        source_options = ["All"] + sorted(tx_filtered["source_system"].unique().tolist())
        filters = st.columns(2)
        with filters[0]:
            selected_metric = st.selectbox("Financial measure", metric_options, key="txn_metric")
        with filters[1]:
            selected_source = st.selectbox("Source system", source_options, key="txn_source")
        if posting_from > posting_to or document_from > document_to:
            st.error("The start date must be on or before the end date.")
            st.stop()
        tx_filtered = tx_filtered[
            tx_filtered["posting_date"].dt.date.between(posting_from, posting_to)
            & tx_filtered["document_date"].dt.date.between(document_from, document_to)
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
            if granularity == "Day":
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%d.%m.%Y")
            elif granularity == "Month":
                months_es = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio", 7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.month.map(months_es) + " " + tx_filtered["posting_date"].dt.year.astype(str)
            else:
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%Y")
            daily = tx_filtered.groupby("time_bucket", as_index=False)["amount_eur"].sum()
            fig = px.bar(daily, x="time_bucket", y="amount_eur", title=f"Gross postings by {granularity.lower()}")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#dce7f7")
            st.plotly_chart(fig, use_container_width=True)
            metric_summary = tx_filtered.groupby("financial_metric", as_index=False).agg(
                transaction_count=("transaction_id", "count"), amount_eur=("amount_eur", "sum")
            )
            st.dataframe(metric_summary, use_container_width=True, hide_index=True)
            display_tx = tx_filtered.copy()
            for date_col in ["posting_date", "document_date"]:
                display_tx[date_col] = display_tx[date_col].dt.strftime("%d.%m.%Y")
            columns = [
                "transaction_id", "source_document_id", "line_item", "posting_date", "document_date",
                "entity_name", "business_line_name", "period_id", "financial_metric", "gl_account",
                "account_description", "dr_cr", "amount_local", "currency", "amount_eur",
                "source_system", "journal_status",
            ]
            st.dataframe(display_tx[columns], use_container_width=True, hide_index=True)
            st.download_button("Download transaction detail", display_tx[columns].to_csv(index=False), "finops_ai_transactions.csv", "text/csv")
    st.caption("Amounts are positive gross line values; D/C indicates debit or credit. Signed amount is debit-positive and credit-negative. Illustrative subledger-style records, not a balanced general ledger.")

with data_tab:
    st.subheader("Relational data architecture")
    st.markdown(
        '<div class="section-note">A navigable overview of the dimensions, financial facts and transaction-level lineage that power the dashboard.</div>',
        unsafe_allow_html=True,
    )
    table_descriptions = {
        "entities": ("Legal entities", "Master data", "entity_id · PK", "Currency, region and legal-entity attributes"),
        "business_lines": ("Business lines", "Master data", "business_line_id · PK", "Insurance portfolio segmentation"),
        "periods": ("Reporting periods", "Time dimension", "period_id · PK", "Monthly start and end dates"),
        "fx_rates": ("FX rates", "Reference data", "fx_rate_id · PK", "Period and currency conversion to EUR"),
        "actuals": ("Actuals", "Financial fact", "actual_id · PK", "Monthly actual financial measures"),
        "budgets": ("Budgets", "Financial fact", "budget_id · PK", "Monthly plan and budget measures"),
        "transactions": ("Transactions", "Posting-level fact", "transaction_id · PK", "Dated source movements linked to actuals"),
        "daily_budget_phasing": ("Daily budget phasing", "Planning fact", "budget_day_id · PK", "Estimated daily allocation of monthly budget"),
        "balance_snapshots": ("Balance snapshots", "Point-in-time fact", "snapshot_id · PK", "Month-end technical reserve balances"),
    }
    preferred_order = ["entities", "business_lines", "periods", "fx_rates", "actuals", "budgets", "transactions", "daily_budget_phasing", "balance_snapshots"]
    for row_start in range(0, len(preferred_order), 4):
        cards = st.columns(4)
        for column_index, name in enumerate(preferred_order[row_start:row_start + 4]):
            frame = tables[name]
            title, layer, key, description = table_descriptions[name]
            with cards[column_index]:
                st.markdown(
                    f'<div class="model-card"><div class="model-name">{title}</div>'
                    f'<div class="model-meta">{layer} · {len(frame):,} records</div>'
                    f'<div class="model-key">{key}</div><div class="model-meta">{description}</div></div>',
                    unsafe_allow_html=True,
                )
    st.markdown("### Relationship map")
    node_labels = ["Entities", "Business lines", "Reporting periods", "FX rates", "Actuals", "Budgets", "Transactions", "Daily budget phasing", "Balance snapshots"]
    node_colors = [
        "rgba(110,174,245,.95)", "rgba(110,174,245,.95)", "rgba(110,174,245,.95)",
        "rgba(176,157,239,.95)", "rgba(88,199,171,.95)", "rgba(88,199,171,.95)",
        "rgba(244,181,108,.95)", "rgba(176,157,239,.95)", "rgba(88,199,171,.95)",
    ]
    links = {
        "source": [0, 1, 2, 2, 0, 1, 2, 0, 1, 2, 4, 5, 0, 1, 2, 4],
        "target": [4, 4, 4, 3, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 8],
        "value": [1] * 16,
    }
    relation_fig = go.Figure(data=[go.Sankey(
        arrangement="snap",
        node=dict(
            pad=28, thickness=18, line=dict(color="rgba(220,235,255,.25)", width=1),
            label=node_labels, color=node_colors,
            hovertemplate="%{label}<extra></extra>",
        ),
        link=dict(
            source=links["source"], target=links["target"], value=links["value"],
            color="rgba(157,200,255,.28)",
            hovertemplate="%{source.label} → %{target.label}<extra></extra>",
        ),
    )])
    relation_fig.update_layout(
        height=390, margin=dict(l=12, r=12, t=16, b=12),
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e5efff", size=12),
    )
    st.plotly_chart(relation_fig, use_container_width=True)
    relation_rows = [
        ("entities", "entity_id", "actuals / budgets / transactions", "1 : N"),
        ("business_lines", "business_line_id", "actuals / budgets / transactions", "1 : N"),
        ("periods", "period_id", "actuals / budgets / fx_rates / transactions", "1 : N"),
        ("actuals", "actual_id", "transactions / balance_snapshots", "1 : N"),
        ("budgets", "budget_id", "daily_budget_phasing", "1 : N"),
        ("periods + currency", "composite key", "fx_rates", "Unique"),
        ("entity + period + business line", "composite grain", "actuals / budgets", "Unique"),
    ]
    st.markdown("### Referential relationships")
    st.dataframe(
        pd.DataFrame(relation_rows, columns=["Parent / key", "Key type", "Child tables", "Cardinality"]),
        use_container_width=True, hide_index=True,
    )
    st.markdown("### Dataset inventory")
    inventory = pd.DataFrame([
        {
            "Table": table_descriptions[name][0],
            "Technical name": name,
            "Layer": table_descriptions[name][1],
            "Records": len(tables[name]),
            "Columns": len(tables[name].columns),
        }
        for name in preferred_order
    ])
    st.dataframe(inventory, use_container_width=True, hide_index=True)
    with st.expander("Inspect monthly finance model", expanded=False):
        display_model = k.copy()
        for date_col in ["period_start_date", "period_end_date"]:
            display_model[date_col] = display_model[date_col].dt.strftime("%d.%m.%Y")
        st.dataframe(display_model, use_container_width=True, hide_index=True)
        st.download_button(
            "Download filtered finance model", display_model.to_csv(index=False),
            "finops_ai_filtered_model.csv", "text/csv",
        )
    with st.expander("Inspect source tables", expanded=False):
        source_table = st.selectbox("Source table", preferred_order, key="model_source_table")
        st.dataframe(tables[source_table], use_container_width=True, hide_index=True)
        st.download_button(
            "Download selected source table", tables[source_table].to_csv(index=False),
            f"finops_ai_{source_table}.csv", "text/csv",
        )

st.caption(
    "All figures are synthetic. Combined ratio = (claims incurred + acquisition costs + operating expenses) / "
    "insurance revenue in this prototype. Not a universal statutory or actuarial definition."
)
