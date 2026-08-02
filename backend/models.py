"""Database and data-loading helpers for the retail analytics platform."""

from __future__ import annotations

import sqlite3
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "retail.db"
DATASET_PATH = BASE_DIR / "online_retail.xlsx"
CACHE_PATH = BASE_DIR / "retail_data_cache.pkl"


def get_db_connection():
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS saved_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            report_type TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    conn.commit()
    conn.close()


@lru_cache(maxsize=1)
def _load_data_cached() -> pd.DataFrame:
    if CACHE_PATH.exists():
        try:
            cached = pd.read_pickle(CACHE_PATH)
            if isinstance(cached, pd.DataFrame) and not cached.empty:
                return cached.copy()
        except Exception:
            pass

    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    df = pd.read_excel(DATASET_PATH)
    df.columns = [str(col).strip().replace(" ", "_").lower() for col in df.columns]
    if "invoicedate" not in df.columns:
        df = df.rename(columns={"InvoiceDate": "invoicedate"})

    df["invoicedate"] = pd.to_datetime(df["invoicedate"], errors="coerce")
    df = df.dropna(subset=["invoicedate"]).copy()
    df = df[df["quantity"] > 0].copy()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unitprice"] = pd.to_numeric(df["unitprice"], errors="coerce")
    df["revenue"] = df["quantity"] * df["unitprice"]
    df["country"] = df.get("country", pd.Series(["Unknown"] * len(df))).fillna("Unknown")
    df["description"] = df.get("description", pd.Series(["Unknown"] * len(df))).fillna("Unknown")
    df["customerid"] = pd.to_numeric(df.get("customerid", pd.Series([np.nan] * len(df))), errors="coerce")
    df["stockcode"] = df.get("stockcode", pd.Series(["Unknown"] * len(df))).astype(str)
    df["invoiceno"] = df.get("invoiceno", pd.Series(["unknown"] * len(df))).astype(str)

    try:
        df.to_pickle(CACHE_PATH)
    except Exception:
        pass

    return df


def load_data() -> pd.DataFrame:
    return _load_data_cached().copy()
