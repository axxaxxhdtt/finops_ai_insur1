# FinOps AI dashboard guide

## Global reporting window

Choose the reporting window in the sidebar using one of three levels:

- **Day:** select exact start and end dates.
- **Month:** select the first and last calendar month.
- **Year:** select the first and last calendar year.

The same selection controls headline KPIs, transaction postings and KPI trend charts. Trend charts automatically use the selected level; there is no separate time-aggregation control.

Monthly actuals and budgets retain their source grain. If a day-level window intersects a month, the monthly budget analysis and monthly controls evaluate the complete reporting month. They do not prorate monthly values to days.

## Headline KPI definitions

| KPI | Definition | Interpretation |
|---|---|---|
| Insurance revenue | Sum of posted insurance revenue | Revenue volume in the selected window |
| Claims ratio | Claims incurred / insurance revenue | Claims cost intensity |
| Combined ratio | (Claims incurred + acquisition costs + operating expenses) / insurance revenue | Prototype underwriting cost ratio; definitions vary by reporting basis |
| Underwriting result | Revenue - claims incurred - acquisition costs - operating expenses | Simplified underwriting contribution |
| Gross premiums | Sum of posted gross premiums | Premium production volume |
| Claims paid / incurred | Claims paid / claims incurred | Cash settlement indicator; not reserve adequacy |
| Acquisition ratio | Acquisition costs / insurance revenue | Acquisition cost intensity |
| Operating expense ratio | Operating expenses / insurance revenue | Operating expense intensity |

Ratios are calculated from aggregated numerators and denominators for the selected window. Trend ratios are recalculated for each chart bucket; they are not averages of row-level ratios.

## KPI trend charts

Each headline KPI has an individual trend chart. The chart bucket follows the global filter:
- Day: posting date.
- Month: calendar month.
- Year: calendar year.

Only dates with source transaction postings appear in the trend. The sample dataset uses synthetic posting dates and is intended to demonstrate the model, not reproduce a production ledger calendar.

## Variance control threshold

The threshold applies to monthly actual-versus-budget controls for revenue and incurred claims:

`variance_pct = abs(actual - budget) / abs(budget)`

An exception is created when `variance_pct` is greater than or equal to the selected threshold. A zero budget is excluded because a percentage variance is undefined. Negative-value controls are independent of this threshold. The exception output displays actual, budget, absolute EUR variance, percentage variance and the threshold used.

## Financial interpretation safeguards

- No daily budget is invented from monthly budget data.
- Partial-month date selections do not prorate monthly actuals or budgets.
- Technical reserves are point-in-time balances; snapshots must not be summed across dates.
- Combined ratio and underwriting result are prototype management definitions and require alignment with the applicable accounting and actuarial basis before production use.
