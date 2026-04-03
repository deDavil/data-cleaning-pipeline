import pandas as pd
import numpy as np


def analyze(df: pd.DataFrame) -> dict:
    results = {}

    # Summary statistics
    numeric = df.select_dtypes(include=[np.number])
    results["summary"] = numeric.describe().to_dict()

    # Category breakdown
    if "category" in df.columns:
        cat_stats = df.groupby("category").agg(
            order_count=("category", "size"),
            total_revenue=("total", "sum"),
            avg_order_value=("total", "mean"),
        ).round(2)
        results["categories"] = cat_stats.to_dict("index")

    # Monthly trends
    if "order_date" in df.columns and df["order_date"].notna().any():
        monthly = df.set_index("order_date").resample("ME").agg(
            orders=("total", "count"),
            revenue=("total", "sum"),
        ).round(2)
        results["monthly"] = {
            "labels": [d.strftime("%Y-%m") for d in monthly.index],
            "orders": monthly["orders"].tolist(),
            "revenue": monthly["revenue"].tolist(),
        }

    # Status distribution
    if "status" in df.columns:
        results["status_dist"] = df["status"].value_counts().to_dict()

    # Outlier summary
    if "is_outlier" in df.columns:
        outliers = df[df["is_outlier"]]
        results["outlier_summary"] = {
            "count": len(outliers),
            "avg_total": round(outliers["total"].mean(), 2) if len(outliers) else 0,
            "max_total": round(outliers["total"].max(), 2) if len(outliers) else 0,
        }

    return results
