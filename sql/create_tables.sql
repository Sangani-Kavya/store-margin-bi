DROP TABLE IF EXISTS orders_fact;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    sub_category TEXT
);

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    segment TEXT,
    region TEXT,
    state TEXT
);

CREATE TABLE orders_fact (
    row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT,
    order_date TEXT,
    product_id TEXT,
    customer_id TEXT,
    quantity INTEGER,
    discount REAL,
    sales REAL,
    profit REAL
);