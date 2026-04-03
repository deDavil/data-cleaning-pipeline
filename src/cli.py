import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

from src.cleaner import clean_dataset
from src.analyzer import analyze
from src.reporter import generate_report


def main():
    parser = argparse.ArgumentParser(description="Clean and analyze CSV datasets")
    parser.add_argument("input", help="Path to input CSV file")
    parser.add_argument("-o", "--output-dir", default="output", help="Output directory (default: output)")
    parser.add_argument("--date-col", default="order_date", help="Date column name (default: order_date)")
    parser.add_argument("--no-report", action="store_true", help="Skip HTML report generation")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    input_path = Path(args.input)
    if not input_path.exists():
        logging.error(f"File not found: {input_path}")
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    logging.info(f"Reading {input_path}")
    df = pd.read_csv(input_path)
    logging.info(f"Loaded {len(df)} rows")

    df_clean, stats = clean_dataset(df, date_col=args.date_col)
    logging.info(f"Cleaning complete: {stats['clean_rows']} rows remaining")

    clean_path = output_dir / f"{input_path.stem}_clean.csv"
    df_clean.to_csv(clean_path, index=False)
    logging.info(f"Clean data saved to {clean_path}")

    analysis = analyze(df_clean)

    if not args.no_report:
        report_path = output_dir / f"{input_path.stem}_report.html"
        generate_report(stats, analysis, str(report_path))
        logging.info(f"Report saved to {report_path}")

    logging.info("Done")


if __name__ == "__main__":
    main()
