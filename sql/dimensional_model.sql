-- Create Gold Schema
CREATE SCHEMA IF NOT EXISTS gold;


-- =====================================
-- DIM_CUSTOMER
-- =====================================

CREATE TABLE IF NOT EXISTS gold.dim_customer (
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id TEXT UNIQUE NOT NULL,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    city TEXT,
    region TEXT,
    segment TEXT,
    registration_date DATE
);


-- =====================================
-- DIM_PRODUCT
-- =====================================

CREATE TABLE IF NOT EXISTS gold.dim_product (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id TEXT UNIQUE NOT NULL,
    product_name TEXT,
    category TEXT,
    sub_category TEXT,
    brand TEXT,
    unit_price NUMERIC(12,2),
    unit_cost NUMERIC(12,2)
);


-- =====================================
-- DIM_STORE
-- =====================================

CREATE TABLE IF NOT EXISTS gold.dim_store (
    store_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id TEXT UNIQUE NOT NULL,
    store_name TEXT,
    city TEXT,
    region TEXT,
    store_type TEXT,
    opened_date DATE
);


-- =====================================
-- FACT_SALES
-- Grain: One row per order line
-- =====================================

CREATE TABLE IF NOT EXISTS gold.fact_sales (
    sales_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    line_id TEXT UNIQUE NOT NULL,
    order_id TEXT NOT NULL,

    customer_key BIGINT REFERENCES gold.dim_customer(customer_key),
    product_key BIGINT REFERENCES gold.dim_product(product_key),
    store_key BIGINT REFERENCES gold.dim_store(store_key),
    date_key INTEGER REFERENCES gold.dim_date(date_key),

    channel TEXT,
    payment_method TEXT,

    quantity INTEGER,
    unit_price NUMERIC(12,2),
    discount_pct NUMERIC(5,2),

    gross_amount NUMERIC(14,2),
    discount_amount NUMERIC(14,2),
    net_sales NUMERIC(14,2)
);