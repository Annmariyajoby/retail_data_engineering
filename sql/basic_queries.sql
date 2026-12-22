-- =========================================
-- RETAIL DATA PLATFORM
-- BASIC SQL AND DATA QUALITY CHECKS
-- =========================================

-- 1. CHECK ROW COUNTS

SELECT 'customers' AS table_name, COUNT(*) AS total_rows
FROM staging.customers

UNION ALL

SELECT 'products', COUNT(*)
FROM staging.products

UNION ALL

SELECT 'stores', COUNT(*)
FROM staging.stores

UNION ALL

SELECT 'orders', COUNT(*)
FROM staging.orders

UNION ALL

SELECT 'sales_details', COUNT(*)
FROM staging.sales_details;


-- 2. FIND DUPLICATE CUSTOMERS

SELECT
    LOWER(TRIM(email)) AS normalized_email,
    COUNT(*) AS duplicate_count
FROM staging.customers
GROUP BY LOWER(TRIM(email))
HAVING COUNT(*) > 1;


-- 3. FIND MISSING CUSTOMER IDs IN ORDERS

SELECT COUNT(*) AS missing_customer_ids
FROM staging.orders
WHERE customer_id IS NULL
   OR TRIM(customer_id) = '';


-- 4. FIND INVALID STORE REFERENCES

SELECT COUNT(*) AS invalid_store_references
FROM staging.orders o
LEFT JOIN staging.stores s
    ON o.store_id = s.store_id
WHERE s.store_id IS NULL;


-- 5. FIND INVALID QUANTITIES

SELECT COUNT(*) AS invalid_quantities
FROM staging.sales_details
WHERE quantity IS NULL
   OR TRIM(quantity) = ''
   OR quantity !~ '^[0-9]+$'
   OR quantity::INTEGER <= 0;


-- 6. FIND DUPLICATE SALES TRANSACTIONS

SELECT
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_pct,
    COUNT(*) AS occurrences
FROM staging.sales_details
GROUP BY
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_pct
HAVING COUNT(*) > 1;


-- 7. FIND MISSING OR INVALID PRODUCT PRICES

SELECT *
FROM staging.products
WHERE unit_price IS NULL
   OR TRIM(unit_price) = ''
   OR unit_price !~ '^[0-9]+(\.[0-9]+)?$';


-- 8. FIND MESSY CUSTOMER CITY NAMES

SELECT
    city,
    COUNT(*) AS occurrences
FROM staging.customers
GROUP BY city
ORDER BY city;


-- 9. FIND INVALID ORDER DATES

SELECT *
FROM staging.orders
WHERE order_date IS NULL
   OR TRIM(order_date) = ''
   OR (
       order_date ~ '^\d{4}-\d{2}-\d{2}$'
       AND NOT pg_input_is_valid(order_date, 'date')
   );


-- 10. FIND ALTERNATE DATE FORMATS

SELECT *
FROM staging.orders
WHERE order_date ~ '^\d{2}/\d{2}/\d{4}$';


-- 11. FIND INVALID PRODUCT REFERENCES IN SALES

SELECT COUNT(*) AS invalid_product_references
FROM staging.sales_details sd
LEFT JOIN staging.products p
    ON sd.product_id = p.product_id
WHERE p.product_id IS NULL;


-- 12. FIND INVALID ORDER REFERENCES IN SALES

SELECT COUNT(*) AS invalid_order_references
FROM staging.sales_details sd
LEFT JOIN staging.orders o
    ON sd.order_id = o.order_id
WHERE o.order_id IS NULL;


-- 13. FIND INVALID DISCOUNT VALUES

SELECT *
FROM staging.sales_details
WHERE discount_pct IS NULL
   OR TRIM(discount_pct) = ''
   OR discount_pct !~ '^[0-9]+(\.[0-9]+)?$'
   OR (
       discount_pct ~ '^[0-9]+(\.[0-9]+)?$'
       AND discount_pct::NUMERIC NOT IN (0, 5, 10, 15, 20)
   );


-- 14. FIND MISSING CUSTOMER EMAILS

SELECT COUNT(*) AS missing_emails
FROM staging.customers
WHERE email IS NULL
   OR TRIM(email) = '';


-- 15. FIND MISSING PRODUCT NAMES

SELECT COUNT(*) AS missing_product_names
FROM staging.products
WHERE product_name IS NULL
   OR TRIM(product_name) = '';


-- 16. CHECK NEGATIVE OR ZERO PRODUCT PRICES

SELECT *
FROM staging.products
WHERE unit_price ~ '^[0-9]+(\.[0-9]+)?$'
  AND unit_price::NUMERIC <= 0;


-- 17. CHECK NEGATIVE OR ZERO PRODUCT COSTS

SELECT *
FROM staging.products
WHERE unit_cost ~ '^[0-9]+(\.[0-9]+)?$'
  AND unit_cost::NUMERIC <= 0;


-- 18. CHECK CUSTOMER SEGMENTS

SELECT
    segment,
    COUNT(*) AS total_customers
FROM staging.customers
GROUP BY segment
ORDER BY segment;


-- 19. CHECK ORDER CHANNELS

SELECT
    channel,
    COUNT(*) AS total_orders
FROM staging.orders
GROUP BY channel
ORDER BY channel;


-- 20. CHECK PAYMENT METHODS

SELECT
    payment_method,
    COUNT(*) AS total_orders
FROM staging.orders
GROUP BY payment_method
ORDER BY payment_method;