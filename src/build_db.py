"""Create a small star-schema sales database (SQLite) with synthetic data.
To use real data instead (e.g. Olist or Superstore), load it into SQLite and edit SCHEMA_NOTES in llm.py.
Run: python src/build_db.py
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "data" / "sales.db"
random.seed(7)

DDL = """
DROP TABLE IF EXISTS fact_sales; DROP TABLE IF EXISTS dim_product; DROP TABLE IF EXISTS dim_customer; DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, product_name TEXT, category TEXT, unit_price REAL);
CREATE TABLE dim_customer (customer_id INTEGER PRIMARY KEY, customer_name TEXT, city TEXT, segment TEXT);
CREATE TABLE dim_date (date_id INTEGER PRIMARY KEY, full_date TEXT, year INTEGER, quarter INTEGER, month INTEGER, month_name TEXT);
CREATE TABLE fact_sales (sale_id INTEGER PRIMARY KEY, date_id INTEGER, product_id INTEGER, customer_id INTEGER,
  quantity INTEGER, discount REAL, revenue REAL,
  FOREIGN KEY(date_id) REFERENCES dim_date(date_id), FOREIGN KEY(product_id) REFERENCES dim_product(product_id),
  FOREIGN KEY(customer_id) REFERENCES dim_customer(customer_id));
"""

def main():
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(DDL)
    cats = {"Electronics": ["Phone", "Laptop", "Earbuds", "Smartwatch"], "Furniture": ["Desk", "Chair", "Shelf"],
            "Clothing": ["Jacket", "Jeans", "Sneakers", "T-Shirt"], "Grocery": ["Coffee", "Tea", "Snacks"]}
    products = []
    pid = 1
    for c, items in cats.items():
        for it in items:
            price = round(random.uniform(5, 900) if c != "Grocery" else random.uniform(2, 30), 2)
            products.append((pid, it, c, price)); pid += 1
    con.executemany("INSERT INTO dim_product VALUES (?,?,?,?)", products)
    cities = ["Pune", "Mumbai", "Nashik", "Delhi", "Bengaluru", "Hyderabad"]
    segs = ["Consumer", "Corporate", "Small Business"]
    customers = [(i, f"Customer {i}", random.choice(cities), random.choice(segs)) for i in range(1, 201)]
    con.executemany("INSERT INTO dim_customer VALUES (?,?,?,?)", customers)
    d, dates = date(2024, 1, 1), []
    while d <= date(2026, 11, 30):
        dates.append((int(d.strftime("%Y%m%d")), d.isoformat(), d.year, (d.month - 1) // 3 + 1, d.month, d.strftime("%B")))
        d += timedelta(days=1)
    con.executemany("INSERT INTO dim_date VALUES (?,?,?,?,?,?)", dates)
    rows = []
    for sid in range(1, 20001):
        dt = random.choice(dates); p = random.choice(products); qty = random.randint(1, 5)
        disc = random.choice([0, 0, 0, 0.05, 0.1, 0.2])
        rows.append((sid, dt[0], p[0], random.randint(1, 200), qty, disc, round(qty * p[3] * (1 - disc), 2)))
    con.executemany("INSERT INTO fact_sales VALUES (?,?,?,?,?,?,?)", rows)
    con.commit(); con.close()
    print(f"Built {DB} with {len(rows)} sales rows")

if __name__ == "__main__":
    main()
