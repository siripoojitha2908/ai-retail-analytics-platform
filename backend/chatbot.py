"""Simple AI-style assistant for retail questions."""

from __future__ import annotations

import pandas as pd


def get_chatbot_reply(question: str, df: pd.DataFrame) -> str:
    question_lower = question.lower()
    if "increase" in question_lower or "sales" in question_lower:
        monthly = df.groupby(df["invoicedate"].dt.to_period("M"))["revenue"].sum().sort_index()
        current = monthly.iloc[-1] if len(monthly) else 0
        previous = monthly.iloc[-2] if len(monthly) > 1 else 0
        change = round(((current - previous) / previous) * 100, 1) if previous else 0
        return f"Sales are trending {change:+.1f}% versus the previous month, with the strongest contribution coming from the latest revenue period."
    if "product" in question_lower and "best" in question_lower:
        best_product = df.groupby("description")["revenue"].sum().sort_values(ascending=False).index[0]
        return f"The top-performing product is {best_product}, which led revenue generation in this dataset."
    if "customer" in question_lower and "revenue" in question_lower:
        top_customer = df.groupby("customerid")["revenue"].sum().sort_values(ascending=False).index[0]
        return f"Customer {top_customer} generated the highest revenue in the current analysis."
    if "inventory" in question_lower or "stock" in question_lower:
        top_products = df.groupby("description")["quantity"].sum().sort_values(ascending=False).head(3)
        return "Prioritize restocking the highest-volume products: " + ", ".join(top_products.index.tolist()) + "."
    return "I can help summarize revenue, customer value, product performance, and inventory priorities."
