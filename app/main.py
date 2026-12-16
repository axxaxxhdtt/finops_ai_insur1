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
    build_balance_snapshot_model,
)
from finops.finance.kpis import calculate_kpis
from finops.automation.controls import detect_exceptions

st.set_page_config(
    page_title="FinOps AI | Insurance Finance Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# SAP Fiori-inspired Horizon visual system: light shell, clear hierarchy and restrained SAP blue.
st.markdown(
    """
    <style>
    :root {
      --sap-blue: #0a6ed1; --sap-blue-dark: #085caf;
      --sap-text: #223548; --sap-muted: #5b738b;
      --sap-border: #d9e0e6; --sap-surface: #ffffff; --sap-background: #f5f6f7;
    }
    html, body, [class*="css"] { font-family: "72", "Arial", sans-serif; color: var(--sap-text); }
    .stApp { background: var(--sap-background); color: var(--sap-text); }
    [data-testid="stHeader"] { background: #fff; border-bottom: 1px solid var(--sap-border); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] { background: #fff; border-right: 1px solid var(--sap-border); }
    [data-testid="stSidebar"] > div:first-child { background: #fff; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2.5rem; max-width: 1680px; }
    h1, h2, h3 { color: #1d2d3e !important; letter-spacing: -.015em; font-weight: 600 !important; }
    p, label, [data-testid="stMarkdownContainer"] { color: var(--sap-text); }
    [data-testid="stCaptionContainer"], .stCaption { color: var(--sap-muted) !important; }
    [data-testid="stMetric"] {
      background: #fff; border: 1px solid var(--sap-border); border-radius: 8px;
      padding: 16px 18px; min-height: 108px; box-shadow: 0 1px 3px rgba(34,53,72,.08);
    }
    [data-testid="stMetricLabel"] { color: var(--sap-muted) !important; font-size: .82rem; }
    [data-testid="stMetricValue"] { color: #1d2d3e !important; font-weight: 600; }
    [data-testid="stTabs"] [role="tablist"] {
      gap: 2px; background: #fff; padding: 0 8px;
      border: 1px solid var(--sap-border); border-radius: 8px 8px 0 0;
    }
    [data-testid="stTabs"] button[role="tab"] {
      color: #475e75; padding: 12px 16px; border-radius: 0; border-bottom: 3px solid transparent;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
      color: var(--sap-blue); background: #fff; border-bottom: 3px solid var(--sap-blue); font-weight: 600;
    }
    [data-testid="stSelectbox"] > div > div, [data-testid="stMultiSelect"] > div > div,
    [data-testid="stDateInput"] > div > div, [data-testid="stTextInput"] > div > div {
      background: #fff; border: 1px solid #89919a; border-radius: 6px; color: var(--sap-text);
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
      border: 1px solid var(--sap-border); border-radius: 8px; overflow: hidden; background: #fff;
    }
    [data-testid="stPlotlyChart"] {
      background: #fff; border: 1px solid var(--sap-border); border-radius: 8px;
      padding: 8px 8px 0; box-shadow: 0 1px 3px rgba(34,53,72,.06);
    }
    .hero {
      padding: 22px 26px; border-radius: 8px; margin: 0 0 18px;
      background: #fff; border: 1px solid var(--sap-border); border-left: 5px solid var(--sap-blue);
      box-shadow: 0 1px 3px rgba(34,53,72,.07);
    }
    .hero-kicker { color: var(--sap-blue); text-transform: uppercase; letter-spacing: .09em; font-size: .72rem; font-weight: 700; }
    .hero-title { font-size: 2.25rem; font-weight: 600; color: #1d2d3e; margin: 4px 0; }
    .hero-sub { color: var(--sap-muted); font-size: 1rem; }
    .section-note { color: var(--sap-muted); font-size: .88rem; margin-top: -.25rem; }
    .model-card {
      background: #fff; border: 1px solid var(--sap-border); border-radius: 8px;
      padding: 16px 18px; min-height: 132px; box-shadow: 0 1px 3px rgba(34,53,72,.06);
    }
    .model-name { color: #1d2d3e; font-weight: 600; font-size: 1rem; }
    .model-meta { color: var(--sap-muted); font-size: .78rem; margin-top: 5px; }
    .model-key { color: var(--sap-blue); font-size: .78rem; margin-top: 10px; }
    .stButton button, .stDownloadButton button {
      border-radius: 6px; border: 1px solid var(--sap-blue); background: var(--sap-blue);
      color: #fff; font-weight: 600;
    }
    .stButton button:hover, .stDownloadButton button:hover {
      border-color: var(--sap-blue-dark); background: var(--sap-blue-dark); color: #fff;
    }
    [data-testid="stAlert"] { border-radius: 6px; border: 1px solid var(--sap-border); }
    [data-testid="stSidebar"] [data-testid="stAlert"] { background: #f5faff; }
    [data-testid="stExpander"] { background: #fff; border: 1px solid var(--sap-border); border-radius: 8px; }
    [data-testid="stMetricDelta"] { font-size: .78rem; }
    div[data-testid="stVerticalBlock"] > div:has(> [data-testid="stHorizontalBlock"]) { min-width: 0; }
    hr { border-color: var(--sap-border); }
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

@st.cache_data(show_spinner="Loading and validating finance data...")
def load_dashboard_data(data_dir: str):
    source_tables = load_tables(Path(data_dir))
    data_issues = validate_relational_data(source_tables)
    if data_issues:
        return source_tables, data_issues, None, None, None
    finance_model = build_finance_model(source_tables)
    transaction_model = build_transaction_model(source_tables)
    snapshot_model = build_balance_snapshot_model(source_tables)
    return source_tables, [], finance_model, transaction_model, snapshot_model


try:
    tables, issues, base, transaction_base, balance_snapshot_base = load_dashboard_data(
        str(ROOT / "data" / "sample" / "relational")
    )
    if issues:
        st.error(f"Relational data quality gate: {len(issues)} issue(s)")
        st.dataframe(pd.DataFrame(issues), use_container_width=True, hide_index=True)
        st.stop()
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
date_level = st.sidebar.selectbox(
    "Date range granularity", ["Day", "Month", "Year"], index=1,
    help="Choose whether the reporting window is defined by exact dates, calendar months or calendar years. Charts use the same granularity automatically.",
    key="global_date_level",
)
if date_level == "Day":
    selected_range = st.sidebar.date_input(
        "Exact date range",
        value=(period_dim["period_start_date"].min().date(), period_dim["period_end_date"].max().date()),
        min_value=min_date, max_value=max_date, format="DD/MM/YYYY", key="global_day_range",
    )
    if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
        start_date, end_date = selected_range
    elif isinstance(selected_range, (tuple, list)) and len(selected_range) == 1:
        start_date = end_date = selected_range[0]
    else:
        start_date = end_date = selected_range
elif date_level == "Month":
    period_dim["month_key"] = period_dim["period_start_date"].dt.strftime("%Y-%m")
    month_keys = sorted(period_dim["month_key"].unique())
    c_start, c_end = st.sidebar.columns(2)
    start_month = c_start.selectbox("From month", month_keys, index=0, format_func=lambda x: pd.Timestamp(f"{x}-01").strftime("%b %Y"), key="global_start_month")
    end_month = c_end.selectbox("To month", month_keys, index=len(month_keys)-1, format_func=lambda x: pd.Timestamp(f"{x}-01").strftime("%b %Y"), key="global_end_month")
    if month_keys.index(start_month) > month_keys.index(end_month):
        st.sidebar.error("The start month must be on or before the end month.")
        st.stop()
    start_date = pd.Timestamp(f"{start_month}-01").date()
    end_date = (pd.Timestamp(f"{end_month}-01") + pd.offsets.MonthEnd(1)).date()
else:
    year_values = sorted(period_dim["period_start_date"].dt.year.unique().tolist())
    c_start, c_end = st.sidebar.columns(2)
    start_year = c_start.selectbox("From year", year_values, index=0, key="global_start_year")
    end_year = c_end.selectbox("To year", year_values, index=len(year_values)-1, key="global_end_year")
    if start_year > end_year:
        st.sidebar.error("The start year must be on or before the end year.")
        st.stop()
    start_date = pd.Timestamp(year=int(start_year), month=1, day=1).date()
    end_date = pd.Timestamp(year=int(end_year), month=12, day=31).date()
if start_date > end_date:
    st.sidebar.error("The start of the reporting window must be on or before its end.")
    st.stop()
st.sidebar.caption("Daily actuals use dated postings; budgets remain monthly; reserves use month-end snapshots. Chart grouping follows the selected date granularity.")
st.sidebar.caption("EUR consolidation uses the synthetic period FX table.")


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

def flow(metric):
    return float(daily_tx.loc[daily_tx["financial_metric"] == metric, "amount_eur"].sum())

revenue = flow("insurance_revenue")
premiums = flow("premiums")
claims = flow("claims_incurred")
paid = flow("claims_paid")
acquisition = flow("acquisition_costs")
opex = flow("operating_expenses")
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
}


def eur(value):
    return f"€{value:,.0f}"


def pct(value):
    return f"{value:.1%}" if value is not None and pd.notna(value) else "N/A"


def month_name(value):
    months_es = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    stamp = pd.Timestamp(value)
    return f"{months_es[stamp.month - 1]} {stamp.year}"


reporting_summary = (
    f"{date_level} reporting window: {start_date.strftime('%d.%m.%Y')} – "
    f"{end_date.strftime('%d.%m.%Y')} · {len(daily_tx):,} postings · "
    f"{daily_tx['entity_name'].nunique()} entities · "
    f"{daily_tx['business_line_name'].nunique()} business lines"
)
st.caption(reporting_summary)
st.sidebar.markdown("### Reporting window summary")
st.sidebar.info(reporting_summary)
st.caption("Headline KPIs use transaction postings inside the selected window. Ratios are calculated from aggregated numerators and denominators, not by averaging row-level percentages. Budgets remain monthly; technical reserves use the latest month-end snapshot available on or before the selected end date.")
kpi_cards = [
    ("Insurance revenue", eur(totals["insurance_revenue"]), "Sum of posted insurance revenue within the selected dates."),
    ("Claims ratio", pct(totals["claims_ratio"]), "Claims incurred ÷ insurance revenue. Indicates claims cost intensity."),
    ("Combined ratio", pct(totals["combined_ratio"]), "(Claims incurred + acquisition costs + operating expenses) ÷ insurance revenue. Prototype management measure."),
    ("Underwriting result", eur(totals["underwriting_result"]), "Insurance revenue less claims incurred, acquisition costs and operating expenses."),
    ("Gross premiums", eur(totals["premiums"]), "Sum of posted gross premium movements in the selected window."),
    ("Claims paid / incurred", pct(totals["paid_to_incurred_ratio"]), "Claims paid ÷ claims incurred. Cash settlement indicator, not a reserve adequacy measure."),
    ("Acquisition ratio", pct(totals["acquisition_ratio"]), "Acquisition costs ÷ insurance revenue."),
    ("Operating expense ratio", pct(totals["operating_expense_ratio"]), "Operating expenses ÷ insurance revenue."),
]
for offset in (0, 4):
    cols = st.columns(4)
    for col, card in zip(cols, kpi_cards[offset:offset+4]):
        with col:
            st.metric(card[0], card[1])
            st.caption(card[2])

# KPI trends are part of the main workspace, immediately below the headline cards.
st.subheader(f"KPI trends · grouped by {date_level.lower()}")
st.caption(
    "All charts use the reporting window and portfolio filters shown on the left. "
    "Amounts are summed within each bucket; ratios are recalculated from bucket-level totals."
)
daily_flow = daily_tx.loc[daily_tx["financial_metric"].isin([
    "insurance_revenue", "claims_incurred", "claims_paid",
    "acquisition_costs", "operating_expenses", "premiums",
])].copy()
if date_level == "Day":
    daily_flow["bucket_date"] = daily_flow["posting_date"].dt.normalize()
elif date_level == "Month":
    daily_flow["bucket_date"] = daily_flow["posting_date"].dt.to_period("M").dt.to_timestamp()
else:
    daily_flow["bucket_date"] = daily_flow["posting_date"].dt.to_period("Y").dt.to_timestamp()

metric_order = ["insurance_revenue", "premiums", "claims_incurred", "claims_paid", "acquisition_costs", "operating_expenses"]
if not daily_flow.empty:
    daily_series = (
        daily_flow.pivot_table(
            index="bucket_date", columns="financial_metric", values="amount_eur",
            aggfunc="sum", fill_value=0,
        )
        .reindex(columns=metric_order, fill_value=0)
        .reset_index()
        .sort_values("bucket_date")
    )
    daily_series["underwriting_result"] = (
        daily_series["insurance_revenue"] - daily_series["claims_incurred"]
        - daily_series["acquisition_costs"] - daily_series["operating_expenses"]
    )
    revenue_denominator = daily_series["insurance_revenue"].where(daily_series["insurance_revenue"] != 0)
    claims_denominator = daily_series["claims_incurred"].where(daily_series["claims_incurred"] != 0)
    daily_series["claims_ratio"] = daily_series["claims_incurred"] / revenue_denominator
    daily_series["combined_ratio"] = (
        daily_series["claims_incurred"] + daily_series["acquisition_costs"]
        + daily_series["operating_expenses"]
    ) / revenue_denominator
    daily_series["acquisition_ratio"] = daily_series["acquisition_costs"] / revenue_denominator
    daily_series["operating_expense_ratio"] = daily_series["operating_expenses"] / revenue_denominator
    daily_series["paid_to_incurred_ratio"] = daily_series["claims_paid"] / claims_denominator
    if date_level == "Day":
        daily_series["time_bucket"] = daily_series["bucket_date"].dt.strftime("%d.%m.%Y")
    elif date_level == "Month":
        daily_series["time_bucket"] = daily_series["bucket_date"].map(month_name)
    else:
        daily_series["time_bucket"] = daily_series["bucket_date"].dt.strftime("%Y")

    chart_specs = [
        ("insurance_revenue", "Insurance revenue", "EUR", "Sum of posted insurance revenue."),
        ("claims_ratio", "Claims ratio", "percent", "Claims incurred divided by insurance revenue."),
        ("combined_ratio", "Combined ratio", "percent", "Claims incurred plus acquisition and operating expenses, divided by revenue."),
        ("underwriting_result", "Underwriting result", "EUR", "Revenue less claims incurred and underwriting expenses."),
        ("premiums", "Gross premiums", "EUR", "Sum of posted gross premium movements."),
        ("paid_to_incurred_ratio", "Claims paid / incurred", "percent", "Claims paid divided by claims incurred."),
        ("acquisition_ratio", "Acquisition ratio", "percent", "Acquisition costs divided by insurance revenue."),
        ("operating_expense_ratio", "Operating expense ratio", "percent", "Operating expenses divided by insurance revenue."),
    ]
    for row_idx in range(0, len(chart_specs), 2):
        chart_cols = st.columns(2)
        for col, spec in zip(chart_cols, chart_specs[row_idx:row_idx + 2]):
            metric, title, unit, explanation = spec
            with col:
                st.markdown(f"**{title}**")
                st.caption(explanation)
                fig = px.line(daily_series, x="time_bucket", y=metric, markers=True)
                fig.update_traces(line={"width": 2.5}, marker={"size": 6})
                fig.update_layout(
                    title=None, xaxis_title=None, yaxis_title="EUR" if unit == "EUR" else "%",
                    paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f",
                    margin={"l": 10, "r": 10, "t": 16, "b": 10},
                )
                if unit == "percent":
                    fig.update_yaxes(tickformat=".1%")
                st.plotly_chart(fig, use_container_width=True, key=f"main_kpi_trend_{metric}")
    with st.expander("View KPI trend data", expanded=False):
        st.dataframe(
            daily_series[["time_bucket"] + metric_order + ["underwriting_result"]].copy(),
            use_container_width=True, hide_index=True,
        )
else:
    st.info("No dated financial postings exist in the selected reporting window.")

overview, performance, budget, controls, transactions_tab, data_tab = st.tabs(
    ["Overview", "Performance", "Budget analysis", "Controls & closing", "Transaction explorer", "Data model"]
)

with overview:
    left, right = st.columns(2)
    with left:
        st.caption("Monthly view: each displayed month uses the complete monthly actuals for periods overlapping the global date window.")
        st.subheader("Revenue and underwriting result by reporting month")
        st.caption("Monthly actuals for each selected reporting period. Each point is the sum of the month, not a daily run-rate.")
        trend = k.groupby(["period_end_date", "reporting_period"], as_index=False)[
            ["insurance_revenue_eur", "underwriting_result"]
        ].sum().sort_values("period_end_date")
        trend = trend.melt(
            id_vars=["period_end_date", "reporting_period"],
            var_name="metric", value_name="amount_eur",
        )
        trend["period_label"] = trend["period_end_date"].map(month_name)
        fig = px.line(trend, x="period_label", y="amount_eur", color="metric", markers=True)
        fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Revenue by business line")
        st.caption("Contribution of each selected business line to total insurance revenue in the reporting window.")
        mix = k.groupby("business_line_name", as_index=False)["insurance_revenue_eur"].sum()
        fig = px.pie(mix, names="business_line_name", values="insurance_revenue_eur", hole=0.58)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#354a5f")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Performance by entity")
    st.caption("Compares revenue by legal entity; bar colour represents underwriting result after claims and operating expenses.")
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
    fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
    st.plotly_chart(fig, use_container_width=True)

with performance:
    st.subheader("Insurance performance indicators")
    st.caption("Ratios are calculated from aggregated monthly amounts for the reporting periods overlapping the selected window. Partial-month date selections do not prorate monthly facts.")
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
    fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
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
    fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Detailed KPI records")
    display_cols = [
        "entity_name", "reporting_period_label", "business_line_name",
        "insurance_revenue_eur", "claims_incurred_eur", "claims_ratio",
        "expense_ratio", "combined_ratio", "underwriting_result", "underwriting_margin",
    ]
    st.dataframe(k[display_cols].round(4), use_container_width=True, hide_index=True)

    st.subheader("Technical reserve snapshot")
    st.caption("Technical reserves are point-in-time balances. The dashboard shows the latest month-end snapshot on or before the selected end date; snapshots are never summed across dates.")
    if latest_snapshots.empty:
        st.info("No balance snapshot is available on or before the selected end date.")
    else:
        snapshot_view = latest_snapshots[["entity_name", "business_line_name", "snapshot_date", "amount_local", "currency", "amount_eur"]].copy()
        snapshot_view["snapshot_date"] = snapshot_view["snapshot_date"].dt.strftime("%d.%m.%Y")
        st.dataframe(snapshot_view, use_container_width=True, hide_index=True)

with budget:
    st.subheader("Monthly actual vs budget")
    st.info("Budget comparisons always use complete monthly actual and budget records for each overlapping reporting period. If the selected window is a partial month, the monthly comparison is still a full-month comparison; it is not a daily or prorated variance.")
    st.caption("This view compares complete monthly actuals and monthly budgets for reporting months overlapping the selected date range. It does not prorate either side for partial-month selections.")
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
    fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
    st.caption("The grouped bars compare full-month actual revenue with full-month budget revenue for each selected entity. The variance table below shows actual minus budget.")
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


with controls:
    st.subheader("Automated finance controls")
    st.caption(
        "Read-only controls flag negative financial values for review. "
        "Actual-versus-budget variances remain available in the Budget analysis tab; "
        "The control set is limited to negative-value checks."
    )
    exceptions = detect_exceptions(filtered)
    c1, c2 = st.columns(2)
    c1.metric("Negative-value exceptions", len(exceptions))
    c2.metric("Affected records", int(exceptions["source_row"].nunique()) if not exceptions.empty else 0)
    if exceptions.empty:
        st.success("No negative financial values were detected in the selected monthly records.")
    else:
        st.dataframe(
            exceptions.style.format({"actual_eur": "€{:,.0f}", "amount_eur": "€{:,.0f}"}),
            use_container_width=True, hide_index=True,
        )
        st.download_button(
            "Download exceptions CSV", exceptions.to_csv(index=False),
            "finops_ai_exceptions.csv", "text/csv",
        )
    st.caption(
        "Controls run on monthly fact records for reporting periods overlapping the selected window. "
        "A partial-month selection therefore evaluates the complete monthly record. "
        "Controls are read-only and require human review."
    )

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
            if date_level == "Day":
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%d.%m.%Y")
            elif date_level == "Month":
                months_es = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio", 7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.month.map(months_es) + " " + tx_filtered["posting_date"].dt.year.astype(str)
            else:
                tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%Y")
            daily = tx_filtered.groupby("time_bucket", as_index=False)["amount_eur"].sum()
            fig = px.bar(daily, x="time_bucket", y="amount_eur", title=f"Gross postings by {date_level.lower()}")
            fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font_color="#354a5f")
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
        "balance_snapshots": ("Balance snapshots", "Point-in-time fact", "snapshot_id · PK", "Month-end technical reserve balances"),
    }
    preferred_order = ["entities", "business_lines", "periods", "fx_rates", "actuals", "budgets", "transactions", "balance_snapshots"]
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
    node_labels = ["Entities", "Business lines", "Reporting periods", "FX rates", "Actuals", "Budgets", "Transactions", "Balance snapshots"]
    node_colors = [
        "rgba(110,174,245,.95)", "rgba(110,174,245,.95)", "rgba(110,174,245,.95)",
        "rgba(176,157,239,.95)", "rgba(88,199,171,.95)", "rgba(88,199,171,.95)",
        "rgba(244,181,108,.95)", "rgba(88,199,171,.95)",
    ]
    links = {
        "source": [0, 1, 2, 2, 0, 1, 2, 0, 1, 2, 4],
        "target": [4, 4, 4, 3, 5, 5, 5, 6, 6, 6, 7],
        "value": [1] * 11,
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
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#354a5f", size=12),
    )
    st.plotly_chart(relation_fig, use_container_width=True)
    relation_rows = [
        ("entities", "entity_id", "actuals / budgets / transactions / snapshots", "1 : N"),
        ("business_lines", "business_line_id", "actuals / budgets / transactions / snapshots", "1 : N"),
        ("periods", "period_id", "actuals / budgets / fx_rates / transactions / snapshots", "1 : N"),
        ("actuals", "actual_id", "transactions / balance_snapshots", "1 : N"),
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
