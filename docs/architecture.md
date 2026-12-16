# Architecture

## Current interactive MVP
- **Presentation:** Streamlit multi-tab dashboard with sidebar filters and downloadable extracts.
- **Data ingestion:** six normalized CSV tables loaded by `src/finops/data/relational.py`.
- **Data quality:** primary-key uniqueness, foreign-key integrity, fact grain, FX uniqueness and numeric checks.
- **Finance domain:** deterministic KPI calculations in EUR after period-specific currency translation.
- **Controls:** configurable budget variance threshold and read-only exception detection.
- **Data:** synthetic multi-entity, multi-currency insurance portfolio.

## Relational model
```text
entities (1) --------< actuals >-------- (1) business_lines
    |                     |
    |                     v
    +---------------- reporting_periods
    |                     |
    +----------------< budgets
                          |
reporting_periods (1) ---< fx_rates (period_id + currency)
```
Actuals and budgets share a unique entity-period-business-line grain. Entity functional currency joins to the period FX table for EUR consolidation.

## Design principles
1. Financial calculations are deterministic Python functions, not LLM outputs.
2. AI tools should be read-only and grounded in calculated results.
3. Exceptions require human investigation and approval.
4. Source rows, dimensions and currency translation remain traceable.
5. Never commit secrets or real policyholder/customer data.

## Next increments
SQLite persistence, audit events, exception lifecycle, role-based review, read-only AI function calling, and CI hardening.
