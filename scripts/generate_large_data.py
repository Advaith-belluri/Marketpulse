import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import os

# Ensure the output directory exists
os.makedirs("data/generated", exist_ok=True)

fake = Faker()


def generate_sellers(n):
    return pd.DataFrame({
        "seller_id": [f"S{str(i).zfill(4)}" for i in range(1, n + 1)],
        "seller_name": [fake.company() for _ in range(n)],
        "join_date": [fake.date_between(start_date="-2y", end_date="today") for _ in range(n)]
    })

def generate_products(n, sellers):
    categories = ['Apparel', 'Home', 'Footwear', 'Electronics']
    return pd.DataFrame({
        "product_id": [f"P{str(i).zfill(5)}" for i in range(1, n + 1)],
        "product_name": [fake.word().capitalize() for _ in range(n)],
        "category": [random.choice(categories) for _ in range(n)],
        "seller_id": [random.choice(sellers) for _ in range(n)],
        "price": [round(random.uniform(200, 2000), 2) for _ in range(n)]
    })

def generate_orders(n, products):
    orders = []
    for i in range(1, n + 1):
        pid = random.choice(products)
        q = random.randint(1, 5)
        orders.append({
            "order_id": f"O{str(i).zfill(6)}",
            "product_id": pid,
            "seller_id": pid[:5].replace("P", "S"),
            "order_date": fake.date_between(start_date="-1y", end_date="today"),
            "quantity": q,
            "total_amount": round(q * random.uniform(200, 2000), 2)
        })
    return pd.DataFrame(orders)


if __name__ == "__main__":
    sellers = generate_sellers(1000)
    sellers.to_csv("data/generated/sellers_large.csv", index=False)

    products = generate_products(5000, sellers["seller_id"].tolist())
    products.to_csv("data/generated/products_large.csv", index=False)

    orders = generate_orders(100000, products["product_id"].tolist())
    orders.to_csv("data/generated/orders_large.csv", index=False)

    print(" Large datasets generated in data/generated/")
