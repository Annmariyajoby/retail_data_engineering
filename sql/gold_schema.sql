-- =========================================
-- RETAIL DATA PLATFORM
-- GOLD LAYER - STAR SCHEMA
-- =========================================


-- 1. CREATE GOLD SCHEMA

CREATE SCHEMA IF NOT EXISTS gold;


-- 2. CUSTOMER DIMENSION

CREATE TABLE IF NOT EXISTS gold.dim_customers (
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


-- 3. PRODUCT DIMENSION

CREATE TABLE IF NOT EXISTS gold.dim_products (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id TEXT UNIQUE NOT NULL,
    product_name TEXT,
    category TEXT,
    sub_category TEXT,
    brand TEXT,
    unit_price NUMERIC(12,2),
    unit_cost NUMERIC(12,2)
);


-- 4. STORE DIMENSION

CREATE TABLE IF NOT EXISTS gold.dim_stores (
    store_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id TEXT UNIQUE NOT NULL,
    store_name TEXT,
    city TEXT,
    region TEXT,
    store_type TEXT,
    opened_date DATE
);


-- 5. DATE DIMENSION

CREATE TABLE IF NOT EXISTS gold.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    day INTEGER,
    month INTEGER,
    month_name TEXT,
    quarter INTEGER,
    year INTEGER,
    day_name TEXT,
    day_of_week INTEGER,
    is_weekend BOOLEAN
);


-- 6. FACT SALES TABLE

CREATE TABLE IF NOT EXISTS gold.fact_sales (
    sales_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    line_id TEXT UNIQUE NOT NULL,
    order_id TEXT NOT NULL,

    customer_key BIGINT,
    product_key BIGINT,
    store_key BIGINT,
    date_key INTEGER,

    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12,2) NOT NULL,
    discount_pct NUMERIC(5,2) DEFAULT 0,

    gross_revenue NUMERIC(14,2),
    discount_amount NUMERIC(14,2),
    net_revenue NUMERIC(14,2),

    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_key)
        REFERENCES gold.dim_customers(customer_key),

    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_key)
        REFERENCES gold.dim_products(product_key),

    CONSTRAINT fk_sales_store
        FOREIGN KEY (store_key)
        REFERENCES gold.dim_stores(store_key),

    CONSTRAINT fk_sales_date
        FOREIGN KEY (date_key)
        REFERENCES gold.dim_date(date_key),

    CONSTRAINT chk_sales_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_sales_unit_price
        CHECK (unit_price > 0),

    CONSTRAINT chk_sales_discount
        CHECK (discount_pct BETWEEN 0 AND 100)
);


-- 7. CREATE INDEXES

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer
ON gold.fact_sales(customer_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_product
ON gold.fact_sales(product_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_store
ON gold.fact_sales(store_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_date
ON gold.fact_sales(date_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_order
ON gold.fact_sales(order_id);


-- 8. POPULATE DATE DIMENSION

INSERT INTO gold.dim_date (
    date_key,
    full_date,
    day,
    month,
    month_name,
    quarter,
    year,
    day_name,
    day_of_week,
    is_weekend
)
SELECT
    TO_CHAR(d, 'YYYYMMDD')::INTEGER,
    d::DATE,
    EXTRACT(DAY FROM d)::INTEGER,
    EXTRACT(MONTH FROM d)::INTEGER,
    TO_CHAR(d, 'Month'),
    EXTRACT(QUARTER FROM d)::INTEGER,
    EXTRACT(YEAR FROM d)::INTEGER,
    TO_CHAR(d, 'Day'),
    EXTRACT(ISODOW FROM d)::INTEGER,
    EXTRACT(ISODOW FROM d) IN (6, 7)
FROM GENERATE_SERIES(
    DATE '2023-01-01',
    DATE '2025-12-31',
    INTERVAL '1 day'
) AS dates(d)
ON CONFLICT (date_key) DO NOTHING;


-- 9. VERIFY GOLD TABLES

SELECT
    table_schema,
    table_name
FROM information_schema.tables
WHERE table_schema = 'gold'
ORDER BY table_name;


-- 10. VERIFY DATE DIMENSION

SELECT
    COUNT(*) AS total_dates,
    MIN(full_date) AS first_date,
    MAX(full_date) AS last_date
FROM gold.dim_date;


-- =========================================
-- END OF GOLD STAR SCHEMA
-- =========================================