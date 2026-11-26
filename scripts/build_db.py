from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = ROOT / "data" / "raw" / "superstore.csv"
DB_FILE = ROOT / "data" / "db" / "sales_audit.db"
SCHEMA_FILE = ROOT / "sql" / "create_tables.sql"


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = []
    for col in df.columns:
        name = col.strip().lower().replace(" ", "_").replace("-", "_")
        cleaned.append(name)
    df.columns = cleaned
    return df


def load_database() -> None:
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"Missing raw file at {CSV_FILE}. Put the CSV there first.")

    df = pd.read_csv(CSV_FILE, encoding="latin1")
    df = normalize_columns(df)

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_id", "order_date", "product_id", "customer_id", "sales", "profit"])
    df = df[df["quantity"] > 0].copy()
    df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")

    products_df = (
        df[["product_id", "product_name", "category", "sub_category"]]
        .drop_duplicates(subset=["product_id"])
    )
    customers_df = (
        df[["customer_id", "segment", "region", "state"]]
        .drop_duplicates(subset=["customer_id"])
    )
    orders_df = df[
        ["order_id", "order_date", "product_id", "customer_id", "quantity", "discount", "sales", "profit"]
    ]

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    try:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        products_df.to_sql("products", conn, if_exists="append", index=False)
        customers_df.to_sql("customers", conn, if_exists="append", index=False)
        orders_df.to_sql("orders_fact", conn, if_exists="append", index=False)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    load_database()
    print(f"Database created at: {DB_FILE}")