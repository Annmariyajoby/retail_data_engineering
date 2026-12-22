-- WEEKLY DATA ENGINEERING PROJECT
-- Retail Data Engineering
-- Database: retail_db

CREATE SCHEMA IF NOT EXISTS staging;

-- Customers Table
CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id TEXT,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    city TEXT,
    region TEXT,
    segment TEXT,
    registration_date TEXT
);

-- Products Table
CREATE TABLE IF NOT EXISTS staging.products (
    product_id TEXT,
    product_name TEXT,
    category TEXT,
    sub_category TEXT,
    brand TEXT,
    unit_price TEXT,
    unit_cost TEXT
);

-- Stores Table
CREATE TABLE IF NOT EXISTS staging.stores (
    store_id TEXT,
    store_name TEXT,
    city TEXT,
    region TEXT,
    store_type TEXT,
    opened_date TEXT
);

-- Orders Table
CREATE TABLE IF NOT EXISTS staging.orders (
    order_id TEXT,
    customer_id TEXT,
    store_id TEXT,
    order_date TEXT,
    channel TEXT,
    payment_method TEXT
);

-- Sales Details Table
CREATE TABLE IF NOT EXISTS staging.sales_details (
    line_id TEXT,
    order_id TEXT,
    product_id TEXT,
    quantity TEXT,
    unit_price TEXT,
    discount_pct TEXT
);