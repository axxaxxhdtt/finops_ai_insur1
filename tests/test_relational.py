import pandas as pd
from finops.data.relational import validate_relational_data

def test_relational_model_has_no_key_or_reference_issues():
    tables = {
        "entities": pd.DataFrame({"entity_id": ["E1"]}),
        "business_lines": pd.DataFrame({"business_line_id": ["L1"]}),
        "periods": pd.DataFrame({"period_id": ["2026-01"]}),
        "actuals": pd.DataFrame({"actual_id": ["A1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "budgets": pd.DataFrame({"budget_id": ["B1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "fx_rates": pd.DataFrame({"fx_rate_id": ["F1"], "period_id": ["2026-01"], "currency": ["EUR"], "rate_to_eur": [1.0]}),
    }
    assert validate_relational_data(tables) == []

def test_foreign_key_orphan_is_detected():
    tables = {
        "entities": pd.DataFrame({"entity_id": ["E1"]}),
        "business_lines": pd.DataFrame({"business_line_id": ["L1"]}),
        "periods": pd.DataFrame({"period_id": ["2026-01"]}),
        "actuals": pd.DataFrame({"actual_id": ["A1"], "entity_id": ["UNKNOWN"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "budgets": pd.DataFrame({"budget_id": ["B1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "fx_rates": pd.DataFrame({"fx_rate_id": ["F1"], "period_id": ["2026-01"], "currency": ["EUR"], "rate_to_eur": [1.0]}),
    }
    assert any(issue["code"] == "FOREIGN_KEY" for issue in validate_relational_data(tables))
