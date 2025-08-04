import pandas as pd
import sqlite3

def load_data():
    conn = sqlite3.connect("data/marketplace.db")

    pd.read_csv("data/generated/sellers_large.csv").to_sql("sellers", conn, if_exists="replace", index=False)
    pd.read_csv("data/generated/products_large.csv").to_sql("products", conn, if_exists="replace", index=False)
    pd.read_csv("data/generated/orders_large.csv").to_sql("orders", conn, if_exists="replace", index=False)

    print(" Data loaded into SQLite at data/marketplace.db")
    conn.close()

if __name__ == "__main__":
    load_data()
