import sqlite3

def setup_database(db_path: str = "store.db") -> None:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        city TEXT,
        signup_date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT,
        price REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        total_amount REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )
    """)

    # Helpful indexes for query optimization demos
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_product ON orders(product_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date)")

    customers = [
        (1, "Alice Smith", "alice@example.com", "New York", "2024-11-05"),
        (2, "Bob Jones", "bob@example.com", "Chicago", "2024-12-01"),
        (3, "Charlie Brown", "charlie@example.com", "New York", "2025-01-03"),
        (4, "Diana Prince", "diana@example.com", "Austin", "2025-01-11"),
        (5, "Ethan Hunt", "ethan@example.com", "Seattle", "2025-02-02"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?, ?)", customers
    )

    products = [
        (101, "Laptop", "Electronics", 1200.00),
        (102, "Mechanical Keyboard", "Accessories", 150.00),
        (103, "Desk Lamp", "Furniture", 45.00),
        (104, "Noise-Canceling Headphones", "Electronics", 320.00),
        (105, "Ergonomic Chair", "Furniture", 480.00),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", products
    )

    orders = [
        (1, 1, 101, "2025-01-10", 1, 1200.00),
        (2, 2, 102, "2025-01-12", 2, 300.00),
        (3, 1, 103, "2025-01-15", 1, 45.00),
        (4, 3, 101, "2025-01-16", 1, 1200.00),
        (5, 4, 104, "2025-02-05", 2, 640.00),
        (6, 5, 105, "2025-02-14", 1, 480.00),
        (7, 1, 104, "2025-02-20", 1, 320.00),
        (8, 2, 105, "2025-03-01", 1, 480.00),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders
    )

    conn.commit()
    conn.close()
    print(f"Database '{db_path}' initialized successfully!")

if __name__ == "__main__":
    setup_database()
