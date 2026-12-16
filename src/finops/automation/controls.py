"""Read-only controls that create reviewable finance exceptions."""
import pandas as pd

def detect_exceptions(df: pd.DataFrame, threshold: float = 0.15) -> pd.DataFrame:
    rows = []
    for i, r in df.reset_index(drop=True).iterrows():
        ctx = {
            "entity": r.get("entity_name", r.get("entity", r.get("entity_id", "Unknown"))),
            "period": r.get("reporting_period", r.get("period_id", "Unknown")),
            "business_line": r.get("business_line_name", r.get("business_line", r.get("business_line_id", "Unknown"))),
            "source_row": i + 1,
        }
        def amount(field):
            eur_field = f"{field}_eur"
            return float(r[eur_field] if eur_field in r.index else r[field])
        for field in ["insurance_revenue", "claims_incurred", "premiums", "acquisition_costs", "operating_expenses"]:
            if amount(field) < 0:
                rows.append({**ctx, "control": "NEGATIVE_VALUE", "severity": "high", "field": field, "amount_eur": amount(field), "action": "Review source mapping and sign convention"})
        for actual, budget, name in [
            ("insurance_revenue", "budget_revenue", "REVENUE_VARIANCE"),
            ("claims_incurred", "budget_claims", "CLAIMS_VARIANCE"),
        ]:
            a, b = amount(actual), amount(budget)
            if b and abs(a - b) / abs(b) > threshold:
                rows.append({**ctx, "control": name, "severity": "medium", "field": actual, "amount_eur": a - b, "action": "Investigate drivers and budget assumptions"})
    return pd.DataFrame(rows, columns=["entity", "period", "business_line", "source_row", "control", "severity", "field", "amount_eur", "action"])
