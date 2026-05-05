import os
import duckdb
import kagglehub
import pandas as pd
import streamlit as st

TABLES = [
    "olist_orders_dataset",
    "olist_customers_dataset",
    "olist_order_items_dataset",
    "olist_order_payments_dataset",
    "olist_order_reviews_dataset",
    "olist_products_dataset",
    "olist_sellers_dataset",
    "olist_geolocation_dataset",
    "product_category_name_translation",
]


@st.cache_resource(show_spinner="Chargement des données Olist…")
def get_connection() -> duckdb.DuckDBPyConnection:
    data_path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    conn = duckdb.connect()
    for table in TABLES:
        path = os.path.join(data_path, f"{table}.csv")
        conn.execute(
            f"CREATE VIEW IF NOT EXISTS {table} AS SELECT * FROM read_csv_auto('{path}')"
        )
    return conn


def run_query(sql: str) -> tuple[pd.DataFrame | None, str | None]:
    """Execute SQL against DuckDB. Returns (DataFrame, error_or_None)."""
    try:
        conn = get_connection()
        df = conn.execute(sql).df()
        return df, None
    except Exception as e:
        return None, str(e)
