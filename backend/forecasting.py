"""Forecasting helpers using linear regression for monthly revenue."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def build_forecast(df: pd.DataFrame, horizon: int = 30) -> list[dict]:
    monthly = df.groupby(df["invoicedate"].dt.to_period("M"))["revenue"].sum().sort_index()
    if monthly.empty:
        return []

    x = np.arange(len(monthly)).reshape(-1, 1)
    y = monthly.values
    model = LinearRegression()
    model.fit(x, y)
    future_x = np.arange(len(monthly), len(monthly) + horizon).reshape(-1, 1)
    predictions = model.predict(future_x)

    dates = pd.date_range(start=monthly.index[-1].to_timestamp() + pd.Timedelta(days=1), periods=horizon, freq="D")
    output = []
    for idx, prediction in enumerate(predictions):
        output.append({"date": dates[idx].strftime("%Y-%m-%d"), "forecast": round(float(prediction), 2)})
    return output
