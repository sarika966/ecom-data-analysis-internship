import csv
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "ecom_data.db"
random.seed(42)

FIRST_NAMES = [
    "Ava", "Noah", "Liam", "Mia", "Ethan", "Olivia", "Mason", "Sophia", "Logan", "Isabella",
    "Lucas", "Charlotte", "Elijah", "Amelia", "James", "Harper", "Benjamin", "Evelyn",
    "Alexander", "Abigail"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin"
]

CITIES = [
    "New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
    "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"
]

CATEGORIES = [
    "Electronics", "Home & Kitchen", "Books", "Health & Beauty",
    "Toys & Games", "Sports & Outdoors", "Clothing", "Automotive"
]

PRODUCT_NAMES = [
    "Wireless Earbuds", "Smart Watch", "Bluetooth Speaker", "4K Monitor", "Gaming Mouse",
    "Mechanical Keyboard", "Air Fryer", "Espresso Machine", "Robot Vacuum", "Ceramic Cookware",
    "Yoga Mat", "Treadmill", "Camping Tent", "Mountain Bike Helmet", "Resistance Bands",
    "LED Desk Lamp", "Portable Charger", "Noise Cancelling Headphones", "Smartphone Gimbal",
    " DSLR Camera Bag", "Stainless Steel Water Bottle", "Organic Face Serum",
    "Electric Toothbrush", "Ergonomic Office Chair", "Standing Desk Converter",
    "Linen Duvet Cover", "Memory Foam Pillow", "Smart Home Hub", "Streaming Media Player",
    "Fitness Tracker"
]


def daterange(start_year=2021, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def generate_customers():
    customers = []
    for cid in range(1, 51):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email = f"{first.lower()}.{last.lower()}{cid}@example.com"
        city = random.choice(CITIES)
        join_date = daterange().date().isoformat()
        customers.append(
            {
                "customer_id": cid,
                "first_name": first,
                "last_name": last,
                "email": email,
                "city": city,
                "join_date": join_date,
            }
        )
    return customers


def generate_products():
    products = []
    for pid, name in enumerate(PRODUCT_NAMES[:30], start=1):
        category = random.choice(CATEGORIES)
        price = round(random.uniform(10, 500), 2)
        stock = random.randint(10, 200)
        products.append(
            {
                "product_id": pid,
                "product_name": name.strip(),
                "category": category,
                "price": price,
                "stock_quantity": stock,
            }
        )
    return products


def generate_orders(customers):
    orders = []
    for oid in range(1, 101):
        customer = random.choice(customers)["customer_id"]
        order_date = daterange().date().isoformat()
        orders.append(
            {
                "order_id": oid,
                "customer_id": customer,
                "order_date": order_date,
                "total_amount": 0.0,
            }
        )
    return orders


def generate_order_items(orders, products, target_count=200):
    order_items = []
    product_lookup = {p["product_id"]: p for p in products}

    # Ensure every order has at least one item
    order_ids = [o["order_id"] for o in orders]
    remaining = target_count - len(order_ids)

    def create_item(order_id):
        product_id = random.choice(products)["product_id"]
        unit_price = product_lookup[product_id]["price"]
        quantity = random.randint(1, 5)
        return {
            "order_id": order_id,
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": unit_price,
        }

    for oid in order_ids:
        order_items.append(create_item(oid))

    for _ in range(max(remaining, 0)):
        order_items.append(create_item(random.choice(order_ids)))

    # Assign unique IDs and update order totals
    for idx, item in enumerate(order_items, start=1):
        item["order_item_id"] = idx
        total = item["quantity"] * item["unit_price"]
        next(order for order in orders if order["order_id"] == item["order_id"])["total_amount"] += total

    for order in orders:
        order["total_amount"] = round(order["total_amount"], 2)

    return order_items


def generate_reviews(customers, products):
    reviews = []
    for rid in range(1, 51):
        product_id = random.choice(products)["product_id"]
        customer_id = random.choice(customers)["customer_id"]
        rating = random.randint(1, 5)
        review_date = daterange().date().isoformat()
        reviews.append(
            {
                "review_id": rid,
                "product_id": product_id,
                "customer_id": customer_id,
                "rating": rating,
                "review_date": review_date,
            }
        )
    return reviews


def write_csv(filename, fieldnames, rows):
    path = BASE_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def create_database(customers, products, orders, order_items, reviews):
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL,
                city TEXT NOT NULL,
                join_date TEXT NOT NULL
            );

            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock_quantity INTEGER NOT NULL
            );

            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            );

            CREATE TABLE order_items (
                order_item_id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            );

            CREATE TABLE reviews (
                review_id INTEGER PRIMARY KEY,
                product_id INTEGER NOT NULL,
                customer_id INTEGER NOT NULL,
                rating INTEGER NOT NULL,
                review_date TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(product_id),
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            );
            """
        )

        cursor.executemany(
            """
            INSERT INTO customers (customer_id, first_name, last_name, email, city, join_date)
            VALUES (:customer_id, :first_name, :last_name, :email, :city, :join_date)
            """,
            customers,
        )
        cursor.executemany(
            """
            INSERT INTO products (product_id, product_name, category, price, stock_quantity)
            VALUES (:product_id, :product_name, :category, :price, :stock_quantity)
            """,
            products,
        )
        cursor.executemany(
            """
            INSERT INTO orders (order_id, customer_id, order_date, total_amount)
            VALUES (:order_id, :customer_id, :order_date, :total_amount)
            """,
            orders,
        )
        cursor.executemany(
            """
            INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price)
            VALUES (:order_item_id, :order_id, :product_id, :quantity, :unit_price)
            """,
            order_items,
        )
        cursor.executemany(
            """
            INSERT INTO reviews (review_id, product_id, customer_id, rating, review_date)
            VALUES (:review_id, :product_id, :customer_id, :rating, :review_date)
            """,
            reviews,
        )
        conn.commit()


def main():
    customers = generate_customers()
    products = generate_products()
    orders = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    reviews = generate_reviews(customers, products)

    write_csv(
        "customers.csv",
        ["customer_id", "first_name", "last_name", "email", "city", "join_date"],
        customers,
    )
    write_csv(
        "products.csv",
        ["product_id", "product_name", "category", "price", "stock_quantity"],
        products,
    )
    write_csv(
        "orders.csv",
        ["order_id", "customer_id", "order_date", "total_amount"],
        orders,
    )
    write_csv(
        "order_items.csv",
        ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
        order_items,
    )
    write_csv(
        "reviews.csv",
        ["review_id", "product_id", "customer_id", "rating", "review_date"],
        reviews,
    )

    create_database(customers, products, orders, order_items, reviews)
    print("Database successfully created!")


if __name__ == "__main__":
    main()

