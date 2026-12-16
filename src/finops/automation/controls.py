"""Read-only controls that create reviewable finance exceptions."""
import pandas as pd


def _value(row: pd.Series, field: str) -> float:
    """Read EUR-converted value where available, otherwise local value."""
    for candidate in (f"{field}_eur", field):
        if candidate in row.index and pd.notna(row[candidate]):
            return float(row[candidate])
    return 0.0


def detect_exceptions(df: pd.DataFrame, threshold: float = 0.15) -> pd.DataFrame:
    """Detect negative finance values and actual-vs-budget variances.

    A variance is triggered when abs(actual - budget) / abs(budget)
    is greater than or equal to the configured threshold. A zero budget
    has no meaningful percentage denominator and is not evaluated here.
    """
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1 (inclusive)")

    rows = []
    for i, (_, r) in enumerate(df.reset_index(drop=True).iterrows(), start=1):
        ctx = {
            "entity": r.get("entity_name", r.get("entity", r.get("entity_id", "Unknown"))),
            "period": r.get("reporting_period_label", r.get("reporting_period", r.get("period_id", "Unknown"))),
            "business_line": r.get("business_line_name", r.get("business_line", r.get("business_line_id", "Unknown"))),
            "source_row": i,
        }
        for field in ("insurance_revenue", "claims_incurred", "premiums", "acquisition_costs", "operating_expenses"):
            value = _value(r, field)
            if value < 0:
                rows.append({
                    **ctx, "control": "NEGATIVE_VALUE", "severity": "high",
                    "field": field, "actual_eur": value, "budget_eur": None,
                    "amount_eur": value, "variance_pct": None,
                    "threshold_pct": threshold,
                    "action": "Review source mapping and sign convention",
                })
        for actual_field, budget_field, control_name in (
            ("insurance_revenue", "budget_revenue", "REVENUE_VARIANCE"),
            ("claims_incurred", "budget_claims", "CLAIMS_VARIANCE"),
        ):
            actual = _value(r, actual_field)
            budget = _value(r, budget_field)
            if budget == 0:
                continue
            variance = actual - budget
            variance_pct = abs(variance) / abs(budget)
            if variance_pct + 1e-12 >= threshold:
                rows.append({
                    **ctx, "control": control_name, "severity": "medium",
                    "field": actual_field, "actual_eur": actual,
                    "budget_eur": budget, "amount_eur": variance,
                    "variance_pct": variance_pct, "threshold_pct": threshold,
                    "action": "Investigate drivers and budget assumptions",
                })
    return pd.DataFrame(rows, columns=[
        "entity", "period", "business_line", "source_row", "control",
        "severity", "field", "actual_eur", "budget_eur", "amount_eur",
        "variance_pct", "threshold_pct", "action",
    ])
