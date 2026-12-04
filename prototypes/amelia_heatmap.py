import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supermarket_2025.db"

# Number of products shown on each axis of the heatmap
MAX_PRODUCTS = 12


# Retrieve how often each pair of products is bought in the same transaction,
# separately for every month. Each pair is counted once (a.product_id < b.product_id)
def get_pair_data():
    query = """
        SELECT
            strftime('%Y-%m', t.transaction_date) AS month,
            p1.product_name AS product_a,
            p2.product_name AS product_b,
            COUNT(DISTINCT a.transaction_id) AS co_purchase_count
        FROM TransactionItem AS a
        JOIN TransactionItem AS b
            ON a.transaction_id = b.transaction_id
            AND a.product_id < b.product_id
        JOIN "Transaction" AS t
            ON t.transaction_id = a.transaction_id
        JOIN Product AS p1 ON p1.product_id = a.product_id
        JOIN Product AS p2 ON p2.product_id = b.product_id
        GROUP BY month, a.product_id, b.product_id;
    """

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    return df


# Pair counts for one month. month="All" adds up the whole year
def get_pairs(df, month="All"):
    if month != "All":
        df = df[df["month"] == month]

    return (
        df.groupby(["product_a", "product_b"], as_index=False)["co_purchase_count"]
        .sum()
    )


# Square product-by-product table for the heatmap (top products only)
def get_pair_matrix(pairs):
    if pairs.empty:
        return pd.DataFrame()

    # Mirror each pair so (A, B) and (B, A) both appear
    mirrored = pd.concat([
        pairs.rename(columns={"product_a": "p", "product_b": "q"}),
        pairs.rename(columns={"product_b": "p", "product_a": "q"}),
    ])

    # Keep the products that appear in the most co-purchases
    top = (
        mirrored.groupby("p")["co_purchase_count"].sum()
        .sort_values(ascending=False)
        .head(MAX_PRODUCTS)
        .index.tolist()
    )
    mirrored = mirrored[mirrored["p"].isin(top) & mirrored["q"].isin(top)]

    matrix = mirrored.pivot_table(
        index="p", columns="q", values="co_purchase_count", aggfunc="sum"
    ).reindex(index=top, columns=top)

    # A product cannot be paired with itself: leave the diagonal blank
    for product in top:
        matrix.loc[product, product] = float("nan")

    return matrix


# Test data retrieval
if __name__ == "__main__":
    df = get_pair_data()
    print(df)

    pairs = get_pairs(df)
    print(pairs.sort_values("co_purchase_count", ascending=False).head(10))
    print(get_pair_matrix(pairs))
