# Relational data dictionary

All records are synthetic. CSV files are normalized into dimensions, monthly actuals, budgets, exchange rates and transaction-level postings. IDs are stable technical keys.

## Dimensions
- `entities.csv`: `entity_id` (PK), entity_name, country, region, currency (functional currency).
- `business_lines.csv`: `business_line_id` (PK), business_line_name, segment.
- `reporting_periods.csv`: `period_id` (PK, YYYY-MM), fiscal_year, quarter, month, close_status.
- `fx_rates.csv`: `fx_rate_id` (PK), period_id (FK), currency, rate_to_eur, source. The composite business key is period_id + currency. rate_to_eur means EUR per one unit of source currency.

## Facts
- `actuals.csv`: `actual_id` (PK), entity_id (FK), period_id (FK), business_line_id (FK), insurance_revenue, premiums, claims_paid, claims_incurred, acquisition_costs, operating_expenses, technical_reserves.
- `budgets.csv`: `budget_id` (PK), entity_id (FK), period_id (FK), business_line_id (FK), budget_revenue, budget_premiums, budget_claims, budget_acquisition_costs, budget_operating_expenses.

Actuals and budgets have a unique grain of entity_id + period_id + business_line_id. Each fact joins to dimensions through foreign keys. Currency is inherited from the legal entity and converted to EUR using the period-specific FX rate. Values are synthetic and FX rates are illustrative.

- `transactions.csv`: `transaction_id` (PK), source_document_id, line_item, entity_id (FK), period_id (FK), business_line_id (FK), actual_id (FK to actuals), posting_date, document_date (both `dd.mm.yyyy`), financial_metric, gl_account, account_description, dr_cr (D/C), amount_local, currency, source_system, journal_status. Flow postings map to monthly actuals; synthetic movements are dated within the reporting month. Balance-sheet reserves are deliberately excluded from this flow table.
- `daily_budget_phasing.csv`: `budget_day_id` (PK), budget_id (FK), entity_id, period_id, business_line_id, phasing_date, daily budget measures and `phasing_method`. The prototype allocates each monthly budget evenly across calendar days (`EQUAL_CALENDAR_DAY`); this is an explicit estimate, not an approved daily budget.
- `balance_snapshots.csv`: `snapshot_id` (PK), actual_id (FK), entity_id, period_id, business_line_id, snapshot_date, metric, amount_local, currency, source. Contains month-end technical-reserve balances. These are point-in-time stocks and must not be summed across dates.

Transactions inherit currency from the entity and are translated using period-specific FX rates. `amount_local` is a positive gross line amount; `dr_cr` identifies debit or credit. Signed amount fields are debit-positive / credit-negative analytical fields, not proof of a balanced general ledger. Daily flow reporting aggregates postings by `posting_date`; budget comparison uses the estimated daily phasing table. Technical reserves use the latest available month-end snapshot on or before the selected end date, not daily transaction sums.

## KPI catalogue
- Claims ratio = claims incurred / insurance revenue.
- Acquisition ratio = acquisition costs / insurance revenue.
- Operating expense ratio = operating expenses / insurance revenue.
- Expense ratio = (acquisition costs + operating expenses) / insurance revenue.
- Combined ratio (prototype) = (claims incurred + acquisition costs + operating expenses) / insurance revenue.
- Underwriting result = insurance revenue - claims incurred - acquisition costs - operating expenses.
- Underwriting margin = underwriting result / insurance revenue.
- Paid-to-incurred ratio = claims paid / claims incurred.
- Reserve-to-incurred ratio = technical reserves / claims incurred (portfolio indicator only, not reserve adequacy).
- Premium-to-revenue ratio = premiums / insurance revenue.
- Revenue / claims budget variance = actual - budget; variance percentage = variance / budget.

Ratios are computed from aggregated amounts where displayed as portfolio-level KPIs. They are undefined for zero denominators. These conventions are not statutory or actuarial definitions.
