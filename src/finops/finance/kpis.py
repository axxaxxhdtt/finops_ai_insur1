"""Deterministic insurance finance KPIs; simplified prototype conventions."""
import numpy as np
import pandas as pd
def calculate_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out=df.copy(); revenue=pd.to_numeric(out.insurance_revenue,errors="coerce").replace(0,np.nan); claims=pd.to_numeric(out.claims_incurred,errors="coerce"); acq=pd.to_numeric(out.acquisition_costs,errors="coerce"); opex=pd.to_numeric(out.operating_expenses,errors="coerce")
    out["claims_ratio"]=claims/revenue; out["expense_ratio"]=(acq+opex)/revenue; out["combined_ratio"]=(claims+acq+opex)/revenue
    out["revenue_variance"]=pd.to_numeric(out.insurance_revenue)-pd.to_numeric(out.budget_revenue); out["claims_variance"]=claims-pd.to_numeric(out.budget_claims)
    return out
def aggregate_kpis(df: pd.DataFrame) -> dict:
    revenue=float(df.insurance_revenue.sum()); claims=float(df.claims_incurred.sum()); expenses=float(df.acquisition_costs.sum()+df.operating_expenses.sum())
    return {"insurance_revenue":revenue,"claims_ratio":claims/revenue if revenue else None,"expense_ratio":expenses/revenue if revenue else None,"combined_ratio":(claims+expenses)/revenue if revenue else None}
