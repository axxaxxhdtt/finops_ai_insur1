import pandas as pd
from finops.data.relational import validate_relational_data

def test_relational_model_has_no_key_or_reference_issues():
    tables = {
        "entities": pd.DataFrame({"entity_id": ["E1"], "currency": ["EUR"]}),
        "business_lines": pd.DataFrame({"business_line_id": ["L1"]}),
        "periods": pd.DataFrame({"period_id": ["2026-01"]}),
        "actuals": pd.DataFrame({"actual_id": ["A1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "budgets": pd.DataFrame({"budget_id": ["B1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "fx_rates": pd.DataFrame({"fx_rate_id": ["F1"], "period_id": ["2026-01"], "currency": ["EUR"], "rate_to_eur": [1.0]}),
        "transactions": pd.DataFrame({"transaction_id": ["T1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"], "actual_id": ["A1"], "posting_date": ["05.01.2026"], "document_date": ["04.01.2026"], "amount_local": [100.0], "currency": ["EUR"], "dr_cr": ["D"]}),
    }
    assert validate_relational_data(tables) == []

def test_foreign_key_orphan_is_detected():
    tables = {
        "entities": pd.DataFrame({"entity_id": ["E1"], "currency": ["EUR"]}),
        "business_lines": pd.DataFrame({"business_line_id": ["L1"]}),
        "periods": pd.DataFrame({"period_id": ["2026-01"]}),
        "actuals": pd.DataFrame({"actual_id": ["A1"], "entity_id": ["UNKNOWN"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "budgets": pd.DataFrame({"budget_id": ["B1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "fx_rates": pd.DataFrame({"fx_rate_id": ["F1"], "period_id": ["2026-01"], "currency": ["EUR"], "rate_to_eur": [1.0]}),
        "transactions": pd.DataFrame({"transaction_id": ["T1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"], "actual_id": ["A1"], "posting_date": ["05.01.2026"], "document_date": ["04.01.2026"], "amount_local": [100.0], "currency": ["EUR"], "dr_cr": ["D"]}),
    }
    assert any(issue["code"] == "FOREIGN_KEY" for issue in validate_relational_data(tables))


def test_transaction_orphan_actual_reference_is_detected():
    tables = {
        "entities": pd.DataFrame({"entity_id": ["E1"], "currency": ["EUR"]}),
        "business_lines": pd.DataFrame({"business_line_id": ["L1"]}),
        "periods": pd.DataFrame({"period_id": ["2026-01"]}),
        "actuals": pd.DataFrame({"actual_id": ["A1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "budgets": pd.DataFrame({"budget_id": ["B1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"]}),
        "fx_rates": pd.DataFrame({"fx_rate_id": ["F1"], "period_id": ["2026-01"], "currency": ["EUR"], "rate_to_eur": [1.0]}),
        "transactions": pd.DataFrame({"transaction_id": ["T1"], "entity_id": ["E1"], "period_id": ["2026-01"], "business_line_id": ["L1"], "actual_id": ["MISSING"], "posting_date": ["05.01.2026"], "document_date": ["04.01.2026"], "amount_local": [100.0], "currency": ["EUR"], "dr_cr": ["D"]}),
    }
    assert any(issue["code"] == "FOREIGN_KEY" and "transactions.actual_id" in issue["message"] for issue in validate_relational_data(tables))
