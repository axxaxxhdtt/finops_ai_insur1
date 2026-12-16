"""Interactive Streamlit dashboard for FinOps AI."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import plotly.express as px
import streamlit as st
from finops.data.relational import load_tables, validate_relational_data, build_finance_model, build_transaction_model
from finops.finance.kpis import calculate_kpis, aggregate_kpis
from finops.automation.controls import detect_exceptions

st.set_page_config(page_title="FinOps AI | Insurance Finance Intelligence", page_icon="📊", layout="wide")
st.title("FinOps AI")
st.caption("Intelligent Finance Operations & Transformation Platform | Insurance & Reinsurance")
st.warning("Synthetic portfolio data. EUR consolidation uses illustrative FX rates. KPI conventions are for demonstration, not statutory or actuarial reporting.")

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

st.sidebar.header("Analysis filters")
entities = st.sidebar.multiselect("Legal entity", sorted(base["entity_name"].unique()), default=sorted(base["entity_name"].unique()))
regions = st.sidebar.multiselect("Region", sorted(base["region"].unique()), default=sorted(base["region"].unique()))
lines = st.sidebar.multiselect("Business line", sorted(base["business_line_name"].unique()), default=sorted(base["business_line_name"].unique()))
period_dim = tables["periods"].copy()
period_dim["period_start_date"] = pd.to_datetime(period_dim["period_start_date"], format="%d.%m.%Y")
period_dim["period_end_date"] = pd.to_datetime(period_dim["period_end_date"], format="%d.%m.%Y")
period_dim = period_dim.sort_values("period_start_date")
period_dim["date_range_label"] = period_dim["period_start_date"].dt.strftime("%d.%m.%Y") + " – " + period_dim["period_end_date"].dt.strftime("%d.%m.%Y")
period_labels = period_dim["date_range_label"].tolist()
start_label = st.sidebar.selectbox("From date", period_labels, index=0)
end_label = st.sidebar.selectbox("To date", period_labels, index=len(period_labels)-1)
start_date = period_dim.loc[period_dim["date_range_label"] == start_label, "period_start_date"].iloc[0]
end_date = period_dim.loc[period_dim["date_range_label"] == end_label, "period_end_date"].iloc[0]
if start_date > end_date:
    st.sidebar.error("The start date must be on or before the end date.")
    st.stop()
selected_periods = period_dim.loc[(period_dim["period_start_date"] >= start_date) & (period_dim["period_end_date"] <= end_date), "period_id"].tolist()
st.sidebar.caption("Date format: DD.MM.YYYY. Periods are monthly; choose an inclusive reporting-date range.")
st.sidebar.caption("All consolidated monetary values are translated to EUR using the synthetic period FX table.")
threshold = st.sidebar.slider("Variance control threshold", min_value=5, max_value=50, value=15, step=5, format="%d%%") / 100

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

st.caption(f"Showing {len(filtered):,} fact records | {filtered.entity_name.nunique()} entities | {filtered.business_line_name.nunique()} business lines | {filtered.reporting_period.nunique()} periods")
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

overview, performance, budget, controls, transactions_tab, data_tab = st.tabs(["Overview", "Performance", "Budget analysis", "Controls & closing", "Transaction explorer", "Data model"])

with overview:
    left, right = st.columns(2)
    with left:
        st.subheader("Revenue and underwriting result by reporting month")
        trend = k.groupby(["period_end_date", "reporting_period"], as_index=False)[["insurance_revenue_eur", "underwriting_result"]].sum().sort_values("period_end_date")
        trend = trend.melt(id_vars=["period_end_date", "reporting_period"], var_name="metric", value_name="amount_eur")
        st.plotly_chart(px.line(trend, x="reporting_period", y="amount_eur", color="metric", markers=True), use_container_width=True)
    with right:
        st.subheader("Revenue by business line")
        mix = k.groupby("business_line_name", as_index=False)["insurance_revenue_eur"].sum()
        st.plotly_chart(px.pie(mix, names="business_line_name", values="insurance_revenue_eur", hole=0.55), use_container_width=True)
    st.subheader("Performance by entity")
    entity_view = k.groupby("entity_name", as_index=False).agg(
        revenue_eur=("insurance_revenue_eur", "sum"),
        claims_eur=("claims_incurred_eur", "sum"),
        expenses_eur=("total_expenses", "sum"),
        underwriting_result_eur=("underwriting_result", "sum"),
    )
    st.plotly_chart(px.bar(entity_view, x="entity_name", y="revenue_eur", color="underwriting_result_eur", title="Insurance revenue (EUR), coloured by underwriting result"), use_container_width=True)

with performance:
    st.subheader("Insurance performance indicators")
    ratio_cols = ["claims_ratio", "acquisition_ratio", "operating_expense_ratio", "expense_ratio", "combined_ratio", "underwriting_margin", "paid_to_incurred_ratio", "reserve_to_incurred_ratio", "premium_to_revenue_ratio"]
    choice = st.selectbox("Select KPI for trend analysis", ratio_cols, index=4)
    trend = k.groupby(["period_end_date", "reporting_period"], as_index=False).agg(
        revenue=("insurance_revenue_eur", "sum"),
        claims=("claims_incurred_eur", "sum"),
        paid=("claims_paid_eur", "sum"),
        acquisition=("acquisition_costs_eur", "sum"),
        opex=("operating_expenses_eur", "sum"),
        reserves=("technical_reserves_eur", "sum"),
        premiums=("premiums_eur", "sum"),
    )
    trend = trend.sort_values("period_end_date")
    trend["claims_ratio"] = trend["claims"] / trend["revenue"]
    trend["acquisition_ratio"] = trend["acquisition"] / trend["revenue"]
    trend["operating_expense_ratio"] = trend["opex"] / trend["revenue"]
    trend["expense_ratio"] = (trend["acquisition"] + trend["opex"]) / trend["revenue"]
    trend["combined_ratio"] = (trend["claims"] + trend["acquisition"] + trend["opex"]) / trend["revenue"]
    trend["underwriting_margin"] = (trend["revenue"] - trend["claims"] - trend["acquisition"] - trend["opex"]) / trend["revenue"]
    trend["paid_to_incurred_ratio"] = trend["paid"] / trend["claims"]
    trend["reserve_to_incurred_ratio"] = trend["reserves"] / trend["claims"]
    trend["premium_to_revenue_ratio"] = trend["premiums"] / trend["revenue"]
    st.plotly_chart(px.line(trend, x="reporting_period", y=choice, markers=True, title=f"{choice.replace('_', ' ').title()} by reporting period"), use_container_width=True)
    line_view = k.groupby("business_line_name", as_index=False).agg(
        revenue_eur=("insurance_revenue_eur", "sum"),
        claims_eur=("claims_incurred_eur", "sum"),
        acquisition_eur=("acquisition_costs_eur", "sum"),
        opex_eur=("operating_expenses_eur", "sum"),
    )
    line_view["combined_ratio"] = (line_view["claims_eur"] + line_view["acquisition_eur"] + line_view["opex_eur"]) / line_view["revenue_eur"]
    st.subheader("Combined ratio by business line")
    st.plotly_chart(px.bar(line_view, x="business_line_name", y="combined_ratio", text_auto=".1%"), use_container_width=True)
    st.subheader("Detailed KPI records")
    display_cols = ["entity_name", "reporting_period_label", "business_line_name", "insurance_revenue_eur", "claims_incurred_eur", "claims_ratio", "expense_ratio", "combined_ratio", "underwriting_result", "underwriting_margin"]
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
    budget_view["revenue_variance_pct"] = budget_view["revenue_variance"] / budget_view["budget_revenue"].replace(0, float("nan"))
    st.plotly_chart(px.bar(budget_view.melt("entity_name", value_vars=["actual_revenue", "budget_revenue"], var_name="scenario", value_name="amount_eur"), x="entity_name", y="amount_eur", color="scenario", barmode="group"), use_container_width=True)
    st.dataframe(budget_view.style.format({c: "€{:,.0f}" for c in ["actual_revenue", "budget_revenue", "actual_claims", "budget_claims", "revenue_variance"]}).format({"revenue_variance_pct": "{:.1%}"}), use_container_width=True, hide_index=True)
    st.subheader("Revenue variance by entity and business line")
    detail = k.groupby(["entity_name", "business_line_name"], as_index=False).agg(
        actual_revenue=("insurance_revenue_eur", "sum"),
        budget_revenue=("budget_revenue_eur", "sum"),
    )
    detail["revenue_variance"] = detail["actual_revenue"] - detail["budget_revenue"]
    detail["revenue_variance_pct"] = detail["revenue_variance"] / detail["budget_revenue"].replace(0, float("nan"))
    st.dataframe(detail.style.format({"actual_revenue": "€{:,.0f}", "budget_revenue": "€{:,.0f}", "revenue_variance": "€{:,.0f}", "revenue_variance_pct": "{:.1%}"}), use_container_width=True, hide_index=True)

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
    st.caption("Controls are read-only. Exceptions require investigation and human approval; no journal entries or source records are changed.")


with transactions_tab:
    st.subheader("Transaction-level finance ledger")
    st.caption("Synthetic posting-level data. Posting date drives the reporting period; document date is retained separately for audit and cut-off analysis.")
    tx_filtered = transaction_base[
        transaction_base["entity_name"].isin(entities)
        & transaction_base["region"].isin(regions)
        & transaction_base["business_line_name"].isin(lines)
        & transaction_base["period_id"].isin(selected_periods)
    ].copy()
    if tx_filtered.empty:
        st.info("No transactions match the global filters.")
    else:
        posting_dates = sorted(tx_filtered["posting_date"].dropna().unique())
        document_dates = sorted(tx_filtered["document_date"].dropna().unique())
        posting_labels = [pd.Timestamp(d).strftime("%d.%m.%Y") for d in posting_dates]
        document_labels = [pd.Timestamp(d).strftime("%d.%m.%Y") for d in document_dates]
        date_filters = st.columns(2)
        with date_filters[0]:
            posting_from_label = st.selectbox("Posting date from", posting_labels, index=0, key="txn_post_from")
            posting_to_label = st.selectbox("Posting date to", posting_labels, index=len(posting_labels)-1, key="txn_post_to")
        with date_filters[1]:
            document_from_label = st.selectbox("Document date from", document_labels, index=0, key="txn_doc_from")
            document_to_label = st.selectbox("Document date to", document_labels, index=len(document_labels)-1, key="txn_doc_to")
        metric_options = ["All"] + sorted(tx_filtered["financial_metric"].unique().tolist())
        source_options = ["All"] + sorted(tx_filtered["source_system"].unique().tolist())
        filters = st.columns(2)
        with filters[0]:
            selected_metric = st.selectbox("Financial measure", metric_options, key="txn_metric")
        with filters[1]:
            selected_source = st.selectbox("Source system", source_options, key="txn_source")
        posting_from = pd.to_datetime(posting_from_label, format="%d.%m.%Y")
        posting_to = pd.to_datetime(posting_to_label, format="%d.%m.%Y")
        document_from = pd.to_datetime(document_from_label, format="%d.%m.%Y")
        document_to = pd.to_datetime(document_to_label, format="%d.%m.%Y")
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
            st.plotly_chart(px.bar(daily, x="posting_date_label", y="amount_eur", title="Gross postings by posting date"), use_container_width=True)
            metric_summary = tx_filtered.groupby("financial_metric", as_index=False).agg(transaction_count=("transaction_id", "count"), amount_eur=("amount_eur", "sum"))
            st.dataframe(metric_summary, use_container_width=True, hide_index=True)
            display_tx = tx_filtered.copy()
            for date_col in ["posting_date", "document_date"]:
                display_tx[date_col] = display_tx[date_col].dt.strftime("%d.%m.%Y")
            columns = ["transaction_id", "source_document_id", "line_item", "posting_date", "document_date", "entity_name", "business_line_name", "period_id", "financial_metric", "gl_account", "account_description", "dr_cr", "amount_local", "currency", "amount_eur", "source_system", "journal_status"]
            st.dataframe(display_tx[columns], use_container_width=True, hide_index=True)
            st.download_button("Download transaction detail", display_tx[columns].to_csv(index=False), "finops_ai_transactions.csv", "text/csv")
    st.caption("Amounts are positive gross line values; D/C indicates debit or credit. Signed amount is debit-positive and credit-negative. Illustrative subledger-style records, not a balanced general ledger.")

with data_tab:
    st.subheader("Relational data model")
    st.markdown("**Primary and foreign keys**")
    st.code("entities.entity_id (PK) ──< actuals.entity_id (FK)\nentities.entity_id (PK) ──< budgets.entity_id (FK)\nbusiness_lines.business_line_id (PK) ──< actuals.business_line_id (FK)\nreporting_periods.period_id (PK) ──< actuals.period_id (FK)\nreporting_periods.period_id (PK) ──< fx_rates.period_id (FK)\nactuals.actual_id (PK) ──< transactions.actual_id (FK)\nentities / periods / business_lines ──< transactions\nactuals + budgets: entity_id + period_id + business_line_id (unique grain)\nfx_rates: period_id + currency (unique grain)")
    counts = pd.DataFrame([{"table": name, "records": len(frame)} for name, frame in tables.items()])
    st.dataframe(counts, use_container_width=True, hide_index=True)
    st.subheader("Filtered fact data (EUR translated)")
    display_model = k.copy()
    for date_col in ["period_start_date", "period_end_date"]:
        display_model[date_col] = display_model[date_col].dt.strftime("%d.%m.%Y")
    st.dataframe(display_model, use_container_width=True, hide_index=True)
    st.download_button("Download filtered finance model", display_model.to_csv(index=False), "finops_ai_filtered_model.csv", "text/csv")

st.caption("All figures are synthetic. Combined ratio = (claims incurred + acquisition costs + operating expenses) / insurance revenue in this prototype. Not a universal statutory or actuarial definition.")
