# E-commerce Data Warehouse — dbt Core + DuckDB

Portfolio ETL/ELT project using Python, DuckDB, dbt Core and GitHub Actions. Tableau exports and dashboards are deferred to a later phase.

## Architecture

Python generator → Bronze CSV/dbt seeds → Silver staging + customer SCD Type 2 snapshot → Gold star schema → Tableau exports (future phase).

## Gold models
- `fct_sales`: one row per completed order line
- `dim_customers`: customer history with SCD2 validity dates
- `dim_products`: product attributes
- `dim_dates`: calendar dimension
- `mart_monthly_sales`: monthly revenue, cost, profit and order metrics

## Data quality and reconciliation

The project validates staging-to-dimension relationships, fact-to-dimension keys, SCD Type 2 current records and non-overlapping validity ranges. Singular SQL tests reconcile line-level sales calculations, completed-order payment amounts and monthly aggregates back to the sales fact table. The CI data generator deliberately changes 10 customers so the snapshot test verifies historical versions rather than only testing an unchanged snapshot.

## Tableau exports

After the Gold models and dbt tests pass, `scripts/export_gold.py` exports `dim_customers`, `dim_products`, `dim_dates`, `fct_sales` and `mart_monthly_sales` to `exports/tableau/`. GitHub Actions uploads these CSVs with the DuckDB database and dbt artifacts. The export script discovers the actual dbt schema from DuckDB metadata, so it does not depend on a hard-coded schema name.

## Local setup (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/generate_data.py
dbt debug --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt seed --full-refresh --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt run --select path:models/staging --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt snapshot --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
python scripts/generate_data.py --simulate-customer-changes
dbt seed --select raw_customers --full-refresh --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt run --select stg_customers --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt snapshot --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt run --select path:models/marts --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
dbt test --project-dir dbt_ecommerce --profiles-dir dbt_ecommerce
```

DuckDB file: `warehouse/ecommerce.duckdb`. Override with `DUCKDB_PATH` if needed.

## GitHub Actions
Push to `master` or `main`, open a PR, or manually run **E-commerce dbt DuckDB Pipeline** from Actions. The workflow uploads the database and dbt artifacts for 14 days. No secrets are required.

## SCD2 note
A persistent local DuckDB file retains dbt snapshot history across runs. GitHub-hosted runners are ephemeral, so each CI run starts with a fresh database and snapshot history does not accumulate between runs unless state is persisted/restored. This is a reproducible portfolio demonstration, not a persistent production warehouse.

All source records are synthetic. Tableau work is intentionally out of scope for this ETL phase.

## Tableau visualization documentation

A step-by-step technical guide for the Tableau Public Desktop build is available at [docs/TABLEAU_VISUALIZATION_TECHNICAL_GUIDE.md](docs/TABLEAU_VISUALIZATION_TECHNICAL_GUIDE.md). It documents the four KPI worksheets, dashboard assembly, Revenue sparkline work, observed KPI values, troubleshooting and remaining implementation steps.
