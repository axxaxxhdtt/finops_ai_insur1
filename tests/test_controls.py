import pandas as pd
import pytest

from finops.automation.controls import detect_exceptions


def test_variance_threshold_filters_and_exposes_variance():
    df = pd.DataFrame({
        "entity_name": ["E1", "E2"], "period_id": ["2026-01", "2026-01"],
        "business_line_name": ["Motor", "Motor"],
        "insurance_revenue_eur": [110.0, 112.0], "budget_revenue_eur": [100.0, 100.0],
        "claims_incurred_eur": [60.0, 60.0], "budget_claims_eur": [60.0, 60.0],
        "premiums_eur": [120.0, 120.0], "acquisition_costs_eur": [10.0, 10.0],
        "operating_expenses_eur": [5.0, 5.0],
    })
    at_10 = detect_exceptions(df, threshold=0.10)
    at_15 = detect_exceptions(df, threshold=0.15)
    assert len(at_10[at_10["control"] == "REVENUE_VARIANCE"]) == 2
    assert len(at_15[at_15["control"] == "REVENUE_VARIANCE"]) == 0
    row = at_10[at_10["entity"] == "E1"].iloc[0]
    assert row["variance_pct"] == pytest.approx(0.10)
    assert row["threshold_pct"] == pytest.approx(0.10)
    assert row["amount_eur"] == pytest.approx(10.0)


def test_negative_values_are_independent_of_variance_threshold():
    df = pd.DataFrame({
        "entity_name": ["E1"], "period_id": ["2026-01"], "business_line_name": ["Motor"],
        "insurance_revenue_eur": [-5.0], "budget_revenue_eur": [100.0],
        "claims_incurred_eur": [20.0], "budget_claims_eur": [20.0],
        "premiums_eur": [10.0], "acquisition_costs_eur": [2.0], "operating_expenses_eur": [1.0],
    })
    result = detect_exceptions(df, threshold=0.50)
    assert "NEGATIVE_VALUE" in result["control"].tolist()


def test_variance_threshold_must_be_between_zero_and_one():
    with pytest.raises(ValueError):
        detect_exceptions(pd.DataFrame(), threshold=1.5)
