# Data dictionary

| Field | Description |
|---|---|
| entity | Legal entity / reporting unit |
| reporting_period | Monthly period, YYYY-MM |
| business_line | Insurance portfolio / business line |
| insurance_revenue | Insurance revenue for the period |
| claims_incurred | Claims incurred in the period |
| premiums | Premium volume indicator |
| acquisition_costs | Acquisition costs |
| operating_expenses | Operating expenses |
| technical_reserves | Technical reserves balance |
| budget_revenue | Budgeted insurance revenue |
| budget_claims | Budgeted claims incurred |

Business key: entity + reporting_period + business_line. Monetary values must use a consistent currency within each dataset. Currency is not yet a column; multi-currency processing must not be assumed.
