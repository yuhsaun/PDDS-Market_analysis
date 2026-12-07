import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supermarket_2025.db"

# Spend ranges (change these numbers to adjust the bins)
# Each range includes its lower number: e.g. exactly $100 is in "$100 - $200"
SPEND_BINS = [0, 50, 100, 200, float("inf")]
SPEND_RANGES = ["Under $50", "$50 - $99.99", "$100 - $199.99", "$200 and over"]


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

    # Put each customer into a spend range
    customers["spend_range"] = pd.cut(
        customers["total_spend"].clip(lower=0),
        bins=SPEND_BINS,
        labels=SPEND_RANGES,
        right=False,
    ).astype(str)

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

    # Check how total spend is spread, to help choose the bins
    print(customers["total_spend"].describe())