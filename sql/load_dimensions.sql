-- =====================================
-- LOAD CUSTOMER DIMENSION
-- =====================================

INSERT INTO gold.dim_customers (
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    city,
    region,
    segment,
    registration_date
)
SELECT DISTINCT
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    city,
    region,
    segment,
    NULLIF(registration_date, '')::DATE
FROM staging.customers
ON CONFLICT (customer_id) DO NOTHING;


-- =====================================
-- LOAD PRODUCT DIMENSION
-- =====================================

INSERT INTO gold.dim_products (
    product_id,
    product_name,
    category,
    sub_category,
    brand,
    unit_price,
    unit_cost
)
SELECT DISTINCT
    product_id,
    product_name,
    category,
    sub_category,
    brand,
    NULLIF(unit_price, '')::NUMERIC,
    NULLIF(unit_cost, '')::NUMERIC
FROM staging.products
ON CONFLICT (product_id) DO NOTHING;


-- =====================================
-- LOAD STORE DIMENSION
-- =====================================

INSERT INTO gold.dim_stores (
    store_id,
    store_name,
    city,
    region,
    store_type,
    opened_date
)
SELECT DISTINCT
    store_id,
    store_name,
    city,
    region,
    store_type,
    NULLIF(opened_date, '')::DATE
FROM staging.stores
ON CONFLICT (store_id) DO NOTHING;