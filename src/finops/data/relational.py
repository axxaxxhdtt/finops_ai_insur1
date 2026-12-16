"""Load and validate the synthetic relational insurance finance dataset."""
from pathlib import Path
import pandas as pd

TABLES = {
    "entities": "entities.csv",
    "business_lines": "business_lines.csv",
    "periods": "reporting_periods.csv",
    "actuals": "actuals.csv",
    "budgets": "budgets.csv",
    "fx_rates": "fx_rates.csv",
    "transactions": "transactions.csv",
}
PRIMARY_KEYS = {
    "entities": ["entity_id"],
    "business_lines": ["business_line_id"],
    "periods": ["period_id"],
    "actuals": ["actual_id"],
    "budgets": ["budget_id"],
    "fx_rates": ["fx_rate_id"],
    "transactions": ["transaction_id"],
}
FACT_KEY = ["entity_id", "period_id", "business_line_id"]
NUMERIC_COLUMNS = [
    "insurance_revenue", "premiums", "claims_paid", "claims_incurred",
    "acquisition_costs", "operating_expenses", "technical_reserves",
    "budget_revenue", "budget_premiums", "budget_claims",
    "budget_acquisition_costs", "budget_operating_expenses",
]

def load_tables(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    root = Path(data_dir)
    tables = {name: pd.read_csv(root / filename, dtype=str) for name, filename in TABLES.items()}
    for name in ("actuals", "budgets", "fx_rates", "transactions"):
        for col in tables[name].columns:
            if col not in ("actual_id", "budget_id", "fx_rate_id", "entity_id", "period_id", "business_line_id", "currency", "source", "transaction_id", "source_document_id", "actual_id", "posting_date", "document_date", "financial_metric", "gl_account", "account_description", "dr_cr", "source_system", "journal_status"):
                tables[name][col] = pd.to_numeric(tables[name][col], errors="coerce")
    return tables

def validate_relational_data(tables: dict[str, pd.DataFrame]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for name, key_cols in PRIMARY_KEYS.items():
        df = tables[name]
        if df[key_cols].isna().any().any() or df.duplicated(key_cols).any():
            issues.append({"severity": "critical", "code": "PRIMARY_KEY", "message": f"{name}: null or duplicate primary key"})
    relationships = [
        ("actuals", "entity_id", "entities", "entity_id"),
        ("actuals", "period_id", "periods", "period_id"),
        ("actuals", "business_line_id", "business_lines", "business_line_id"),
        ("budgets", "entity_id", "entities", "entity_id"),
        ("budgets", "period_id", "periods", "period_id"),
        ("budgets", "business_line_id", "business_lines", "business_line_id"),
        ("fx_rates", "period_id", "periods", "period_id"),
        ("transactions", "entity_id", "entities", "entity_id"),
        ("transactions", "period_id", "periods", "period_id"),
        ("transactions", "business_line_id", "business_lines", "business_line_id"),
        ("transactions", "actual_id", "actuals", "actual_id"),
    ]
    for child, child_col, parent, parent_col in relationships:
        invalid = ~tables[child][child_col].isin(tables[parent][parent_col])
        if invalid.any():
            issues.append({"severity": "critical", "code": "FOREIGN_KEY", "message": f"{child}.{child_col}: {int(invalid.sum())} orphan record(s), parent {parent}.{parent_col}"})
    entity_currency = tables["entities"].set_index("entity_id")["currency"]
    expected_currency = tables["transactions"]["entity_id"].map(entity_currency)
    if (expected_currency != tables["transactions"]["currency"]).any():
        issues.append({"severity": "critical", "code": "TRANSACTION_CURRENCY", "message": "Transaction currency does not match the entity functional currency"})
    if tables["transactions"]["amount_local"].isna().any() or (tables["transactions"]["amount_local"] <= 0).any():
        issues.append({"severity": "critical", "code": "TRANSACTION_AMOUNT", "message": "transactions.amount_local must be numeric and greater than zero"})
    if not tables["transactions"]["dr_cr"].isin(["D", "C"]).all():
        issues.append({"severity": "critical", "code": "TRANSACTION_SIGN", "message": "transactions.dr_cr must be D or C"})
    for col in ("posting_date", "document_date"):
        try:
            pd.to_datetime(tables["transactions"][col], format="%d.%m.%Y", errors="raise")
        except (ValueError, TypeError):
            issues.append({"severity": "critical", "code": "TRANSACTION_DATE", "message": f"transactions.{col} must use dd.mm.yyyy"})
    metric_to_actual = {
        "insurance_revenue": "insurance_revenue",
        "premiums": "premiums",
        "claims_paid": "claims_paid",
        "claims_incurred": "claims_incurred",
        "acquisition_costs": "acquisition_costs",
        "operating_expenses": "operating_expenses",
        "technical_reserves": "technical_reserves",
    }
    for metric, actual_col in metric_to_actual.items():
        if actual_col in tables["actuals"].columns:
            tx_totals = tables["transactions"].loc[tables["transactions"]["financial_metric"] == metric].groupby("actual_id")["amount_local"].sum()
            actual_totals = tables["actuals"].set_index("actual_id")[actual_col]
            aligned = tx_totals.reindex(actual_totals.index)
            if aligned.isna().any() or not (aligned.round(2) == actual_totals.round(2)).all():
                issues.append({"severity": "critical", "code": "TRANSACTION_RECONCILIATION", "message": f"transactions do not reconcile to actuals.{actual_col}"})
    for name in ("actuals", "budgets"):
        if tables[name].duplicated(FACT_KEY).any():
            issues.append({"severity": "critical", "code": "FACT_GRAIN", "message": f"{name}: duplicate entity-period-business line grain"})
    fx = tables["fx_rates"]
    if fx.duplicated(["period_id", "currency"]).any():
        issues.append({"severity": "critical", "code": "FX_DUPLICATE", "message": "Duplicate period-currency exchange rates"})
    if fx["rate_to_eur"].isna().any() or (fx["rate_to_eur"] <= 0).any():
        issues.append({"severity": "critical", "code": "FX_RATE", "message": "FX rates must be numeric and greater than zero"})
    for name in ("actuals", "budgets"):
        for col in tables[name].columns:
            if col.startswith(("insurance_", "premiums", "claims_", "acquisition_", "operating_", "technical_", "budget_")):
                if tables[name][col].isna().any():
                    issues.append({"severity": "high", "code": "NUMERIC_VALUE", "message": f"{name}.{col}: missing or non-numeric values"})
    return issues

def build_finance_model(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    actuals = tables["actuals"].copy()
    budgets = tables["budgets"].copy()
    model = actuals.merge(budgets, on=FACT_KEY, how="left", validate="one_to_one")
    model = model.merge(tables["entities"], on="entity_id", how="left", validate="many_to_one")
    model = model.merge(tables["business_lines"], on="business_line_id", how="left", validate="many_to_one")
    model = model.merge(tables["periods"], on="period_id", how="left", validate="many_to_one")
    model = model.merge(
        tables["fx_rates"][["period_id", "currency", "rate_to_eur"]],
        on=["period_id", "currency"], how="left", validate="many_to_one"
    )
    for col in NUMERIC_COLUMNS:
        model[f"{col}_eur"] = model[col] * model["rate_to_eur"]
    model["period_start_date"] = pd.to_datetime(model["period_start_date"], format="%d.%m.%Y", errors="raise")
    model["period_end_date"] = pd.to_datetime(model["period_end_date"], format="%d.%m.%Y", errors="raise")
    model["reporting_period"] = model["period_end_date"].dt.strftime("%d.%m.%Y")
    model["reporting_period_label"] = model["period_start_date"].dt.strftime("%d.%m.%Y") + " – " + model["period_end_date"].dt.strftime("%d.%m.%Y")
    return model


def build_transaction_model(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Enrich transaction-level postings with dimensions and EUR translation."""
    tx = tables["transactions"].copy()
    tx["posting_date"] = pd.to_datetime(tx["posting_date"], format="%d.%m.%Y", errors="raise")
    tx["document_date"] = pd.to_datetime(tx["document_date"], format="%d.%m.%Y", errors="raise")
    tx = tx.merge(tables["entities"].drop(columns=["currency"]), on="entity_id", how="left", validate="many_to_one")
    tx = tx.merge(tables["business_lines"], on="business_line_id", how="left", validate="many_to_one")
    tx = tx.merge(tables["periods"], on="period_id", how="left", validate="many_to_one")
    tx = tx.merge(tables["fx_rates"][["period_id", "currency", "rate_to_eur"]], on=["period_id", "currency"], how="left", validate="many_to_one")
    tx["amount_eur"] = tx["amount_local"] * tx["rate_to_eur"]
    tx["signed_amount_local"] = tx["amount_local"].where(tx["dr_cr"] == "D", -tx["amount_local"])
    tx["signed_amount_eur"] = tx["amount_eur"].where(tx["dr_cr"] == "D", -tx["amount_eur"])
    return tx
