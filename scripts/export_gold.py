import csv
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("DUCKDB_PATH", ROOT / "warehouse" / "ecommerce.duckdb"))
OUTPUT_DIR = ROOT / "exports" / "tableau"
TABLES = [
    "dim_customers",
    "dim_products",
    "dim_dates",
    "fct_sales",
    "mart_monthly_sales",
]


def quote_identifier(value):
    return '"' + value.replace('"', '""') + '"'


def main():
    db_path = DB_PATH if DB_PATH.is_absolute() else ROOT / DB_PATH
    if not db_path.exists():
        raise FileNotFoundError(f"DuckDB database not found: {db_path}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(db_path), read_only=True)
    available = {
        table_name: schema_name
        for schema_name, table_name in connection.execute(
            "select table_schema, table_name from information_schema.tables"
        ).fetchall()
    }

    missing = sorted(set(TABLES) - set(available))
    if missing:
        raise RuntimeError(f"Expected Gold tables are missing: {', '.join(missing)}")

    summary = []
    for table_name in TABLES:
        schema_name = available[table_name]
        query = (
            f"select * from {quote_identifier(schema_name)}."
            f"{quote_identifier(table_name)}"
        )
        cursor = connection.execute(query)
        columns = [item[0] for item in cursor.description]
        rows = cursor.fetchall()
        output_path = OUTPUT_DIR / f"{table_name}.csv"
        with output_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow(columns)
            writer.writerows(rows)
        summary.append((table_name, len(rows), output_path.name))
        print(f"Exported {table_name}: {len(rows)} rows -> {output_path}")

    readme = [
        "# Tableau-ready Gold exports",
        "",
        "Generated from the validated DuckDB Gold layer by scripts/export_gold.py.",
        "All records are synthetic portfolio data.",
        "",
        "| Table | Rows | File |",
        "|---|---:|---|",
    ]
    readme.extend(f"| {name} | {count} | {filename} |" for name, count, filename in summary)
    (OUTPUT_DIR / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    connection.close()


if __name__ == "__main__":
    main()
