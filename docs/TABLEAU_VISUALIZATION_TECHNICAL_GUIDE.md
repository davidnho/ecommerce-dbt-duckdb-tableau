# Tableau Public Desktop — E-commerce Sales Visualization Technical Guide

**Project:** [ecommerce-dbt-duckdb-tableau](https://github.com/davidnho/ecommerce-dbt-duckdb-tableau)  
**Documentation date:** 9 December 2026  
**Primary Tableau source:** `exports/tableau/fct_sales.csv`

> **Build status:** Four KPI worksheets are complete and placed on the `E-commerce Sales Overview` dashboard. The Revenue sparkline has been created and inserted, but its dimensions and formatting still need refinement. Profit, Orders and Units sparklines and the supporting charts remain future work.

## 1. Data pipeline and Tableau source

The repository exports five Gold-layer CSVs with `scripts/export_gold.py`. GitHub Actions uploads them as an artifact after the dbt build and tests.

| CSV | Grain / contents | Tableau use |
|---|---|---|
| `fct_sales.csv` | One row per completed order line; date, order, product, channel, quantity, sales, cost and profit | Primary source for KPI worksheets and Revenue trend |
| `mart_monthly_sales.csv` | Monthly and channel aggregates | Monthly summaries; keep separate from transaction grain unless modeled deliberately |
| `dim_products.csv` | Product attributes | Product labels and category analysis |
| `dim_customers.csv` | Customer attributes with SCD Type 2 versions | Customer analysis using the matching version key |
| `dim_dates.csv` | Calendar attributes | Calendar/date analysis |

Download the latest successful **E-commerce dbt DuckDB Pipeline** artifact from the repository's Actions tab. Extract it and locate `exports/tableau/`. The CSVs are workflow artifacts and may not be committed to the repository; artifacts have limited retention.

In Tableau Public Desktop, choose **Connect → To a File → Text File**, then select `fct_sales.csv`.

## 2. Build the four KPI worksheets

Each KPI is a separate worksheet. Put the measure on **Text** in the Marks card, center-align the text, and use consistent typography.

### Total Revenue
1. Create a worksheet named `Total Revenue`.
2. Drag `Sales Amount` to **Text** and confirm `SUM(Sales Amount)`.
3. Set **Default Properties → Number Format → Currency (Custom)**, two decimal places and thousands separators.
4. Edit the label to `Total Revenue`; center-align and enlarge the value.

Observed worksheet value: **$166,237,748.16**.

### Total Profit
1. Create/open `Total Profit`.
2. Drag `Profit Amount` to **Text** and confirm `SUM(Profit Amount)`.
3. Apply the same currency format as Revenue.
4. Label `Total Profit` and center-align.

Observed worksheet value: **$58,308,727.10**.

### Total Orders
1. Open `Distinct Count Of Orders`.
2. Drag `Order ID` to **Text**.
3. Open the pill menu → **Measure → Count (Distinct)**.
4. Confirm `CNTD(Order ID)`; label `Total Orders` and format as a whole number.

```tableau
COUNTD([Order ID])
```

Distinct count is required because the fact table is at order-line grain and an order can occur on multiple rows. Observed value: **1,424**.

### Total Units Sold
1. Open `Total Units Sold`.
2. Drag `Quantity` to **Text** and confirm `SUM(Quantity)`.
3. Label `Total Units Sold`; format as a whole number.

```tableau
SUM([Quantity])
```

Observed value: **10,505**.

## 3. Assemble the KPI dashboard

1. Select **Dashboard → New Dashboard**.
2. Rename it `E-commerce Sales Overview`.
3. Use a desktop-oriented width around 1200 pixels.
4. Add the four KPI worksheets.
5. Arrange left-to-right: Revenue, Profit, Orders, Units Sold.
6. Use equal-width containers and consistent padding.
7. Enable **Show dashboard title** and set `E-COMMERCE SALES OVERVIEW`.

### Observed KPI values

| KPI | Dashboard display | Aggregation |
|---|---:|---|
| Total Revenue | $166.24M | `SUM(Sales Amount)` |
| Total Profit | $58.31M | `SUM(Profit Amount)` |
| Total Orders | 1,424 | `COUNTD(Order ID)` |
| Total Units Sold | 10,505 | `SUM(Quantity)` |

**Currency note:** The dollar symbol is a display convention in the current workbook. The synthetic source data does not establish a real-world currency; explicitly label the currency if one is assigned later.

## 4. Revenue sparkline — work in progress

A sparkline is a compact time-series line chart below a KPI.

1. Create a worksheet named `Trend - Revenue`.
2. Drag `Order Date` to **Columns**.
3. Choose continuous **Month** (green pill), preserving the year sequence.
4. Drag `Sales Amount` to **Rows` and confirm `SUM(Sales Amount)`.
5. Set Marks to **Line**.
6. Right-click both axes and uncheck **Show Header**.
7. Use **Format → Lines** to set Grid Lines and Zero Lines to **None**.
8. Choose a thin teal/green line and **Fit → Entire View**.
9. Place the sheet below Total Revenue and resize it to a short, wide strip.

The captured dashboard state showed the Revenue sparkline as a floating object that was too narrow/tall. This is an intermediate state, not the final layout. Resize it and align it beneath the Revenue KPI.

Create the remaining trend sheets using the same continuous monthly date axis:

| Worksheet | Columns | Rows |
|---|---|---|
| `Trend - Revenue` | Continuous `MONTH(Order Date)` | `SUM(Sales Amount)` |
| `Trend - Profit` | Continuous `MONTH(Order Date)` | `SUM(Profit Amount)` |
| `Trend - Orders` | Continuous `MONTH(Order Date)` | `COUNTD(Order ID)` |
| `Trend - Units` | Continuous `MONTH(Order Date)` | `SUM(Quantity)` |

Place each trend sheet below its matching KPI, preferably using vertical containers for consistent alignment.

## 5. Issues encountered and fixes

| Issue | Cause | Fix | Status |
|---|---|---|---|
| Revenue and Profit displayed `########` | Full currency strings did not fit KPI card widths | Currency (Custom), Display Units = Millions, 2 decimal places; displays $166.24M and $58.31M | Resolved |
| Order count could be overstated | One Order ID can appear on multiple order-line rows | Use `COUNTD([Order ID])`, not `COUNT` | Resolved |
| KPI cards appeared in an unhelpful order | Sheets were dropped in insertion order | Reordered Revenue → Profit → Orders → Units | Resolved |
| `Distinct Count Of Orders` title wrapped | Worksheet title too long for card width | Renamed worksheet tab to `Orders`; kept in-card label `Total Orders` | Resolved |
| Revenue sparkline was narrow and tall | Inserted as a floating object with unsuitable dimensions | Resize to a short, wide strip or use tiled vertical containers | In progress |
| Sparkline axes/gridlines remained visible in first attempt | Default Tableau formatting was active | Hide both axis headers; Format → Lines → Grid Lines = None and Zero Lines = None | Pending verification |
| Large blank dashboard area below KPIs | Only KPI sheets had been placed | Fill with sparklines and supporting analysis charts | Planned |

## 6. Next implementation steps

1. Finish Revenue sparkline cleanup and resizing.
2. Build Profit, Orders and Units sparklines.
3. Align each sparkline below its matching KPI.
4. Add a monthly Revenue and Profit chart.
5. Add Sales by Channel and Top 10 Products charts.
6. Add date, channel and product/category filters.
7. Test dashboard interactions and publish to Tableau Public.
8. Add the published Tableau URL and a dashboard screenshot to the portfolio.

## 7. Validation and modeling notes

- Use the same workflow artifact when comparing documented figures. Regenerated synthetic data may produce different totals.
- `fct_sales` is at completed order-line grain.
- Use `COUNTD(Order ID)` for unique order counts.
- `mart_monthly_sales` is aggregated by month and channel. Do not physically join it to order-line rows in a way that duplicates monthly totals.
- `dim_customers` contains SCD Type 2 historical versions, so its row count may exceed distinct customers.
- Tableau Public workbooks are public. Do not publish confidential or personal data.

## Repository references

- Gold export script: `scripts/export_gold.py`
- Workflow: `.github/workflows/dbt-pipeline.yml`
- Export directory: `exports/tableau/`
- Main Tableau source: `exports/tableau/fct_sales.csv`
