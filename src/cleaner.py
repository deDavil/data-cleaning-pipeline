import logging
from typing import Optional

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


def clean_dataset(df: pd.DataFrame, date_col: str = "order_date") -> tuple[pd.DataFrame, dict]:
    stats = {"original_rows": len(df)}

    # Remove exact duplicates
    df = df.drop_duplicates()
    stats["duplicates_removed"] = stats["original_rows"] - len(df)
    logger.info(f"Removed {stats['duplicates_removed']} duplicate rows")

    # Standardize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Parse dates (handle mixed formats)
    if date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], format="mixed", dayfirst=False, errors="coerce")
        bad_dates = df[date_col].isna().sum()
        if bad_dates:
            logger.warning(f"{bad_dates} unparseable dates set to NaT")
            stats["bad_dates"] = int(bad_dates)

    # Standardize text columns
    text_cols = df.select_dtypes(include=["object"]).columns
    for col in text_cols:
        df[col] = df[col].str.strip().str.lower()

    # Standardize categories
    if "category" in df.columns:
        replacements = {
            "elctronics": "electronics", "electronicss": "electronics",
            "cloting": "clothing", "colthing": "clothing",
            "hme": "home", "homee": "home",
        }
        df["category"] = df["category"].replace(replacements)

    # Coerce numeric columns
    for col in ["quantity", "unit_price", "total"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Handle missing values
    missing_before = df.isna().sum().sum()
    if "quantity" in df.columns:
        df["quantity"] = df["quantity"].fillna(df["quantity"].median())
    if "unit_price" in df.columns:
        df["unit_price"] = df["unit_price"].fillna(df.groupby("category")["unit_price"].transform("median"))
    if "total" in df.columns:
        mask = df["total"].isna() & df["quantity"].notna() & df["unit_price"].notna()
        df.loc[mask, "total"] = df.loc[mask, "quantity"] * df.loc[mask, "unit_price"]

    stats["missing_values_handled"] = int(missing_before - df.isna().sum().sum())

    # Flag outliers (IQR method on total)
    if "total" in df.columns:
        q1, q3 = df["total"].quantile(0.25), df["total"].quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        df["is_outlier"] = (df["total"] < lower) | (df["total"] > upper)
        stats["outliers_flagged"] = int(df["is_outlier"].sum())
        logger.info(f"Flagged {stats['outliers_flagged']} outlier rows")

    stats["clean_rows"] = len(df)
    return df, stats
