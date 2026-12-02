import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supermarket_2025.db"

# Spend ranges in display order
SPEND_RANGES = ["Under $50", "$50 - $100", "Over $100"]


# Retrieve monthly spend for each customer
def get_spend_data():
    query = """
        SELECT
            strftime('%Y-%m', t.transaction_date) AS month,
            t.customer_id,
            ROUND(SUM(ti.quantity * ti.purchase_price), 2)
                AS spend
        FROM TransactionItem AS ti
        JOIN "Transaction" AS t
            ON ti.transaction_id = t.transaction_id
        WHERE t.customer_id IS NOT NULL
        GROUP BY month, t.customer_id
        ORDER BY month, spend DESC;
    """

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    return df


# Total spend and spend range for each customer
# month="All" adds up the whole year, otherwise only that month
def get_customer_spend(df, month="All"):
    if month != "All":
        df = df[df["month"] == month]

    customers = (
        df.groupby("customer_id", as_index=False)["spend"]
        .sum()
        .rename(columns={"spend": "total_spend"})
    )
    customers["total_spend"] = customers["total_spend"].round(2)

    # Under 50 / 50 to 100 (including 50 and 100) / over 100
    customers["spend_range"] = "Over $100"
    customers.loc[customers["total_spend"] <= 100, "spend_range"] = "$50 - $100"
    customers.loc[customers["total_spend"] < 50, "spend_range"] = "Under $50"

    return customers.sort_values("total_spend", ascending=False)


# Number of customers, percent and average spend in each range
def get_spend_range_summary(customers):
    summary = (
        customers.groupby("spend_range")
        .agg(
            customers=("customer_id", "count"),
            avg_spend=("total_spend", "mean"),
        )
        .reindex(SPEND_RANGES, fill_value=0)
        .reset_index()
    )
    total = summary["customers"].sum()
    summary["avg_spend"] = summary["avg_spend"].fillna(0).round(2)
    summary["percent"] = (summary["customers"] / total * 100).round(1) if total else 0.0

    return summary


# Test data retrieval
if __name__ == "__main__":
    df = get_spend_data()
    print(df)

    customers = get_customer_spend(df)
    print(customers)
    print(get_spend_range_summary(customers))