"""Basket-based product recommendation helpers."""

from __future__ import annotations

import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


def _prepare_recommendation_data(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["invoiceno", "description"])

    normalized = df.copy()
    required_columns = [col for col in ["description", "quantity"] if col in normalized.columns]
    if "customerid" in normalized.columns:
        required_columns.append("customerid")
    normalized = normalized.dropna(subset=required_columns)

    if "invoiceno" not in normalized.columns:
        if "customerid" in normalized.columns:
            normalized["invoiceno"] = normalized["customerid"].fillna(-1).astype(str)
        else:
            normalized["invoiceno"] = normalized.index.astype(str)

    if "invoiceno" in normalized.columns:
        normalized = normalized[~normalized["invoiceno"].astype(str).str.startswith("C")]
    normalized["description"] = normalized["description"].astype(str).str.strip()
    normalized["quantity"] = pd.to_numeric(normalized["quantity"], errors="coerce").fillna(0)
    normalized = normalized[normalized["quantity"] > 0]
    normalized = normalized[normalized["description"] != ""]
    return normalized


def build_similarity_matrix(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    prepared = _prepare_recommendation_data(df)
    if prepared.empty:
        return pd.DataFrame(), []

    if "invoiceno" not in prepared.columns or "description" not in prepared.columns or "quantity" not in prepared.columns:
        return pd.DataFrame(), []

    basket_item_matrix = (
        prepared.groupby(["invoiceno", "description"])["quantity"]
        .sum()
        .unstack(fill_value=0)
        .astype(int)
    )

    if basket_item_matrix.empty:
        return pd.DataFrame(), []

    basket_item_matrix = (basket_item_matrix > 0).astype(int)
    similarity = cosine_similarity(basket_item_matrix.T)
    product_similarity_df = pd.DataFrame(
        similarity,
        index=basket_item_matrix.columns,
        columns=basket_item_matrix.columns,
    )

    for product in product_similarity_df.index:
        product_similarity_df.loc[product, product] = 0.0

    return product_similarity_df, list(product_similarity_df.index)


def get_recommendations(product_name: str | None, top_n: int = 5, similarity_df: pd.DataFrame | None = None) -> list[dict]:
    if similarity_df is None or similarity_df.empty:
        return []

    if not product_name:
        return []

    normalized_name = str(product_name).strip()
    if normalized_name not in similarity_df.index:
        return []

    similar = similarity_df.loc[normalized_name].sort_values(ascending=False).head(top_n + 1)
    recommendations = []
    for item, score in similar.items():
        if str(item) != normalized_name and float(score) > 0:
            recommendations.append({"product": str(item), "score": round(float(score), 3)})
    return recommendations[:top_n]


def build_recommendations(df: pd.DataFrame, product_name: str | None = None, top_n: int = 5) -> list[dict]:
    similarity_df, _ = build_similarity_matrix(df)
    if similarity_df.empty:
        return []

    print("Selected Product:", product_name)
    recommendations = get_recommendations(product_name, top_n=top_n, similarity_df=similarity_df)
    print("Recommendations Generated:", recommendations)
    return recommendations
