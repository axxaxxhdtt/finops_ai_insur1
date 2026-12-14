# Architecture

## Current MVP
- **Presentation:** Streamlit in `app/main.py`.
- **Data quality:** schema, key, numeric and period checks in `src/finops/data`.
- **Finance domain:** deterministic insurance KPI calculations in `src/finops/finance`.
- **Controls:** read-only exception detection in `src/finops/automation`.
- **Data:** synthetic CSV under `data/sample`.

## Design principles
1. Financial calculations are deterministic Python functions, not LLM outputs.
2. AI tools should be read-only and grounded in calculated results.
3. Exceptions require human investigation and approval.
4. Source rows and reporting dimensions remain traceable.
5. Never commit secrets or real policyholder/customer data.

## Next increments
Persistence (SQLite/PostgreSQL), audit events, configurable controls, read-only OpenAI function calling, exception lifecycle and CI hardening.
