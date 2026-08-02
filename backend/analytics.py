"""Analytics helpers for charts, clustering, and insights."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def format_currency(value: float) -> str:
    return f"${value:,.2f}"


def apply_filters(df: pd.DataFrame, request_args) -> pd.DataFrame:
    filtered = df.copy()
    date_from = (request_args.get("date_from") or "").strip()
    date_to = (request_args.get("date_to") or "").strip()
    country = (request_args.get("country") or "").strip()
    product = (request_args.get("product") or "").strip()

    print("Date From:", date_from)
    print("Date To:", date_to)
    print("Rows before filter:", len(df))

    if date_from:
        try:
            parsed_date_from = pd.to_datetime(date_from, errors="coerce")
            if pd.notna(parsed_date_from):
                filtered = filtered[filtered["invoicedate"] >= parsed_date_from]
        except Exception:
            filtered = filtered.iloc[0:0]

    if date_to:
        try:
            parsed_date_to = pd.to_datetime(date_to, errors="coerce")
            if pd.notna(parsed_date_to):
                filtered = filtered[filtered["invoicedate"] <= parsed_date_to]
        except Exception:
            filtered = filtered.iloc[0:0]

    if country and country.lower() != "all":
        filtered = filtered[filtered["country"].astype(str).str.lower() == country.lower()]

    if product and product.lower() != "all":
        filtered = filtered[filtered["description"].astype(str).str.lower() == product.lower()]

    print("Rows after filter:", len(filtered))
    return filtered


def build_insights(df: pd.DataFrame) -> list[dict]:
    monthly = df.groupby(df["invoicedate"].dt.to_period("M"))["revenue"].sum().reset_index()
    monthly["revenue"] = monthly["revenue"].round(2)
    monthly = monthly.sort_values("invoicedate")
    top_country = df.groupby("country")["revenue"].sum().sort_values(ascending=False).head(1)
    top_product = df.groupby("description")["revenue"].sum().sort_values(ascending=False).head(1)
    highest_month = monthly.iloc[-1] if not monthly.empty else None
    lowest_month = monthly.iloc[0] if not monthly.empty else None

    month_growth = 0
    if len(monthly) >= 2:
        month_growth = round(((monthly["revenue"].iloc[-1] - monthly["revenue"].iloc[0]) / monthly["revenue"].iloc[0]) * 100, 1) if monthly["revenue"].iloc[0] else 0

    return [
        {"title": "Highest Revenue Month", "value": highest_month["invoicedate"].strftime("%b %Y") if highest_month is not None else "N/A", "detail": format_currency(float(highest_month["revenue"])) if highest_month is not None else "N/A"},
        {"title": "Lowest Revenue Month", "value": lowest_month["invoicedate"].strftime("%b %Y") if lowest_month is not None else "N/A", "detail": format_currency(float(lowest_month["revenue"])) if lowest_month is not None else "N/A"},
        {"title": "Best Performing Country", "value": top_country.index[0] if not top_country.empty else "N/A", "detail": format_currency(float(top_country.iloc[0])) if not top_country.empty else "N/A"},
        {"title": "Best Selling Product", "value": top_product.index[0] if not top_product.empty else "N/A", "detail": format_currency(float(top_product.iloc[0])) if not top_product.empty else "N/A"},
        {"title": "Customer Growth Trend", "value": f"{month_growth:+.1f}%", "detail": "vs. first month in the period"},
    ]


def build_customer_segments(df: pd.DataFrame) -> dict:
    rfm = (
        df.groupby("customerid")
        .agg(
            recency=("invoicedate", lambda x: (x.max() - x.min()).days),
            frequency=("invoiceno", "nunique"),
            monetary=("revenue", "sum"),
        )
        .reset_index()
    )

    if rfm.empty:
        return {"segments": [], "segment_summary": [], "pie": []}

    features = rfm[["recency", "frequency", "monetary"]]
    features = features.replace([np.inf, -np.inf], np.nan).dropna()
    if len(features) > 5000:
        features = features.sample(5000, random_state=42)

    if len(features) < 2:
        feature_summary = features.copy()
        feature_summary["segment"] = "Regular Customers"
        return {
            "segments": [{"segment": "Regular Customers", "customers": int(len(feature_summary)), "revenue": round(float(feature_summary["monetary"].sum()), 2)}],
            "segment_summary": [{"customers": int(len(feature_summary)), "avg_recency": float(feature_summary["recency"].mean()), "avg_frequency": float(feature_summary["frequency"].mean()), "avg_monetary": float(feature_summary["monetary"].mean()), "segment": "Regular Customers"}],
            "pie": [{"label": "Regular Customers", "value": int(len(feature_summary))}],
        }

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)
    n_clusters = min(4, len(features))
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(scaled)

    cluster_frame = features.copy()
    cluster_frame["cluster"] = labels
    summary = cluster_frame.groupby("cluster").agg(
        customers=("cluster", "size"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
    )
    summary = summary.sort_values(["avg_monetary", "avg_frequency", "avg_recency"], ascending=[False, False, True])
    segment_names = ["VIP Customers", "Loyal Customers", "Regular Customers", "At Risk Customers"]
    summary["segment"] = segment_names[: len(summary)]
    summary = summary.reset_index(drop=True)

    segment_data = []
    for _, row in summary.iterrows():
        segment_data.append({"segment": row["segment"], "customers": int(row["customers"]), "revenue": round(float(row["avg_monetary"]), 2)})

    pie = [{"label": row["segment"], "value": int(row["customers"])} for _, row in summary.iterrows()]
    return {"segments": segment_data, "segment_summary": summary.to_dict(orient="records"), "pie": pie}


def build_product_analytics(df: pd.DataFrame) -> dict:
    product_summary = (
        df.groupby("description")
        .agg(revenue=("revenue", "sum"), quantity=("quantity", "sum"), orders=("invoiceno", "nunique"))
        .reset_index()
    )
    product_summary["profit_approx"] = product_summary["revenue"] * 0.35
    product_summary = product_summary.sort_values("revenue", ascending=False)
    return {
        "top": product_summary.head(10).to_dict(orient="records"),
        "bottom": product_summary.tail(10).sort_values("revenue", ascending=True).to_dict(orient="records"),
        "ranking": product_summary.head(15).to_dict(orient="records"),
    }
