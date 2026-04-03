# Data Cleaning & Analysis Pipeline

Python pipeline that transforms messy CSV datasets into clean, analysis-ready data with automated reporting.

## Features

- **Duplicate detection & removal**
- **Date parsing** — handles mixed formats (ISO, US, EU, text)
- **Text standardization** — whitespace trimming, case normalization, typo correction
- **Missing value handling** — median imputation, calculated fields
- **Outlier detection** — IQR-based flagging
- **Automated analysis** — category breakdowns, monthly trends, summary statistics
- **HTML report generation** — visual report with embedded charts

## Tech Stack

- Python 3.11+
- pandas
- matplotlib
- NumPy
- Jinja2

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Basic — clean and generate report
python main.py data/sample_orders_raw.csv

# Custom output directory
python main.py data/sample_orders_raw.csv -o results/

# Skip report, just clean the data
python main.py data/sample_orders_raw.csv --no-report

# Verbose logging
python main.py data/sample_orders_raw.csv -v
```

## Sample Data

`data/sample_orders_raw.csv` contains 208 rows of intentionally messy e-commerce order data with:
- 8 duplicate rows
- Mixed date formats (ISO, US, EU, text)
- Category typos ("elctronics", "cloting", "hme")
- Missing values in quantity, price, and total columns
- Whitespace in customer names
- Price outliers (orders >$5,000)

## Output

The pipeline produces two files in the output directory:

1. **`*_clean.csv`** — Cleaned dataset with standardized formats, filled values, and an `is_outlier` flag
2. **`*_report.html`** — Visual HTML report including:
   - Cleaning summary (rows processed, duplicates removed, outliers flagged)
   - Revenue by category (bar chart)
   - Monthly revenue trend (line chart)
   - Category breakdown table

## How It Works

1. **Load** — Read CSV with pandas
2. **Deduplicate** — Remove exact duplicate rows
3. **Standardize** — Normalize column names, text case, category labels, date formats
4. **Impute** — Fill missing numerics with median (grouped by category where possible), recalculate totals
5. **Flag** — Mark statistical outliers using IQR method
6. **Analyze** — Compute aggregates, trends, distributions
7. **Report** — Render HTML with embedded matplotlib charts

## License

MIT
