import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supermarket_2025.db"

# Day filter options
DAY_TYPES = ["All days", "Weekdays", "Weekend"]

# Number of quietest hours to highlight as promotion opportunities
QUIET_HOURS = 3

# Weekday numbers from SQLite strftime('%w'): 0 = Sunday ... 6 = Saturday
WEEKEND_DAYS = [0, 6]


# Retrieve revenue and number of transactions
# for every month + weekday + hour
def get_hourly_data():
    query = """
        SELECT
            strftime('%Y-%m', t.transaction_date)               AS month,
            CAST(strftime('%w', t.transaction_date) AS INTEGER) AS weekday,
            CAST(substr(t.transaction_time, 1, 2) AS INTEGER)   AS hour,
            COUNT(DISTINCT t.transaction_id)                    AS transactions,
            SUM(ti.quantity * ti.purchase_price)                AS revenue
        FROM TransactionItem AS ti
        JOIN "Transaction" AS t
            ON ti.transaction_id = t.transaction_id
        GROUP BY month, weekday, hour
        ORDER BY month, weekday, hour;
    """

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    return df


# Keep only the selected month and day type
def filter_hourly(df, month="All", day_type="All days"):
    if month != "All":
        df = df[df["month"] == month]

    if day_type == "Weekdays":
        df = df[~df["weekday"].isin(WEEKEND_DAYS)]
    elif day_type == "Weekend":
        df = df[df["weekday"].isin(WEEKEND_DAYS)]

    return df


# Revenue and transactions for each hour, and which hours are quiet
# (quiet = the QUIET_HOURS hours with the lowest value of the selected metric)
def get_hour_summary(df, month="All", day_type="All days", metric="revenue"):

    # Opening hours = first to last hour that appears anywhere in the data,
    # so hours with no sales inside opening time still show as 0
    hours = range(int(df["hour"].min()), int(df["hour"].max()) + 1)

    summary = (
        filter_hourly(df, month, day_type)
        .groupby("hour")[["transactions", "revenue"]]
        .sum()
        .reindex(hours, fill_value=0)
        .reset_index()
    )

    summary["revenue"] = summary["revenue"].round(2)
    summary["avg_basket"] = (
        summary["revenue"] / summary["transactions"].replace(0, pd.NA)
    ).fillna(0).astype(float).round(2)
    summary["hour_label"] = summary["hour"].map(lambda h: f"{h:02d}:00")

    average = summary[metric].mean()
    quietest = summary.nsmallest(QUIET_HOURS, metric).index
    summary["quiet"] = summary.index.isin(quietest)

    return summary, round(float(average), 2)


# Top products sold in one hour (for the selected month and day type)
def get_top_products(hour, month="All", day_type="All days", limit=10):
    query = """
        SELECT
            p.product_name,
            SUM(ti.quantity)                               AS quantity,
            ROUND(SUM(ti.quantity * ti.purchase_price), 2) AS revenue,
            COUNT(DISTINCT t.transaction_id)               AS transactions
        FROM TransactionItem AS ti
        JOIN "Transaction" AS t
            ON ti.transaction_id = t.transaction_id
        JOIN Product AS p
            ON ti.product_id = p.product_id
        WHERE CAST(substr(t.transaction_time, 1, 2) AS INTEGER) = :hour
          AND (:month = 'All' OR strftime('%Y-%m', t.transaction_date) = :month)
          AND (
                :day_type = 'All days'
             OR (:day_type = 'Weekend'
                 AND CAST(strftime('%w', t.transaction_date) AS INTEGER) IN (0, 6))
             OR (:day_type = 'Weekdays'
                 AND CAST(strftime('%w', t.transaction_date) AS INTEGER) NOT IN (0, 6))
          )
        GROUP BY p.product_id, p.product_name
        ORDER BY quantity DESC, revenue DESC
        LIMIT :limit;
    """

    params = {"hour": int(hour), "month": month, "day_type": day_type, "limit": limit}

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn, params=params)

    return df


# Test data retrieval
if __name__ == "__main__":
    df = get_hourly_data()
    print(df.head(10))

    summary, average = get_hour_summary(df)
    print(summary)
    print(f"Average revenue per hour: {average}")

    quietest = summary.sort_values("revenue").iloc[0]
    print(f"\nTop products at the quietest hour ({quietest['hour_label']}):")
    print(get_top_products(quietest["hour"]))