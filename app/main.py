"""Streamlit entry point for FinOps AI."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
import pandas as pd
import plotly.express as px
import streamlit as st
from finops.data.validation import validate_finance_data
from finops.finance.kpis import calculate_kpis,aggregate_kpis
from finops.automation.controls import detect_exceptions
st.set_page_config(page_title="FinOps AI",page_icon="📊",layout="wide")
st.title("FinOps AI"); st.caption("Finance operations & transformation | Insurance and reinsurance")
st.warning("Prototype using synthetic data. Outputs require finance/actuarial review; no accounting postings are performed.")
sample=ROOT/"data/sample/insurance_finance_sample.csv"; upload=st.sidebar.file_uploader("Upload finance CSV",type=["csv"])
try: df=pd.read_csv(upload) if upload else pd.read_csv(sample)
except Exception as exc: st.error(f"Cannot read file: {exc}"); st.stop()
issues=validate_finance_data(df)
if issues: st.error(f"Data quality gate: {len(issues)} issue(s)"); st.dataframe(pd.DataFrame(issues),use_container_width=True); st.stop()
for c in ["insurance_revenue","claims_incurred","premiums","acquisition_costs","operating_expenses","technical_reserves","budget_revenue","budget_claims"]: df[c]=pd.to_numeric(df[c])
k=calculate_kpis(df); totals=aggregate_kpis(df); variance=float(df.insurance_revenue.sum()-df.budget_revenue.sum())
a,b,c,d=st.columns(4); a.metric("Insurance revenue",f"{totals['insurance_revenue']:,.0f}"); b.metric("Claims ratio",f"{totals['claims_ratio']:.1%}" if totals["claims_ratio"] is not None else "N/A"); c.metric("Combined ratio*",f"{totals['combined_ratio']:.1%}" if totals["combined_ratio"] is not None else "N/A"); d.metric("Revenue vs budget",f"{variance:,.0f}")
left,right=st.columns(2)
with left:
    g=df.groupby("entity",as_index=False)[["insurance_revenue","budget_revenue"]].sum().melt("entity",var_name="measure",value_name="amount"); st.subheader("Revenue vs budget by entity"); st.plotly_chart(px.bar(g,x="entity",y="amount",color="measure",barmode="group"),use_container_width=True)
with right:
    g=k.groupby("business_line",as_index=False).combined_ratio.mean(); st.subheader("Average combined ratio by line"); st.plotly_chart(px.bar(g,x="business_line",y="combined_ratio"),use_container_width=True)
st.subheader("Control exceptions"); e=detect_exceptions(df)
if e.empty: st.success("No exceptions under the current control rules.")
else: st.dataframe(e,use_container_width=True,hide_index=True)
st.subheader("Dataset and calculated metrics"); st.dataframe(k,use_container_width=True,hide_index=True)
st.caption("* Simplified prototype convention: (claims incurred + acquisition costs + operating expenses) / insurance revenue. Not a universal statutory or actuarial definition.")
