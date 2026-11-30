import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supermarket_2025.db"


# Retrieve monthly product revenue
def get_revenue_data():
    query = """
        SELECT
            strftime('%Y-%m', t.transaction_date) AS month,
            p.product_id,
            p.product_name,
            ROUND(SUM(ti.quantity * ti.purchase_price), 2)
                AS total_revenue
        FROM TransactionItem AS ti
        JOIN "Transaction" AS t
            ON ti.transaction_id = t.transaction_id
        JOIN Product AS p
            ON ti.product_id = p.product_id
        GROUP BY month, p.product_id, p.product_name
        ORDER BY month, total_revenue DESC;
    """

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    return df


# Test data retrieval
if __name__ == "__main__":
    df = get_revenue_data()
    print(df)