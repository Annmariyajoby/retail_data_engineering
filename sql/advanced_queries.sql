-- =========================================
-- RETAIL DATA PLATFORM
-- ADVANCED SQL AND PERFORMANCE OPTIMIZATION
-- =========================================


-- 1. CREATE CLEAN TEMPORARY SALES TABLE

DROP TABLE IF EXISTS analytics_sales;

CREATE TEMP TABLE analytics_sales AS

WITH valid_orders AS (
    SELECT
        order_id,
        customer_id,
        store_id,
        CASE
            WHEN order_date ~ '^\d{4}-\d{2}-\d{2}$'
             AND pg_input_is_valid(order_date, 'date')
            THEN order_date::DATE

            WHEN order_date ~ '^\d{2}/\d{2}/\d{4}$'
             AND pg_input_is_valid(
                 SUBSTRING(order_date, 7, 4) || '-' ||
                 SUBSTRING(order_date, 4, 2) || '-' ||
                 SUBSTRING(order_date, 1, 2),
                 'date'
             )
            THEN TO_DATE(order_date, 'DD/MM/YYYY')

            ELSE NULL
        END AS order_date
    FROM staging.orders
),

valid_sales AS (
    SELECT
        line_id,
        order_id,
        product_id,

        CASE
            WHEN pg_input_is_valid(quantity, 'integer')
            THEN quantity::INTEGER
            ELSE NULL
        END AS quantity,

        CASE
            WHEN pg_input_is_valid(unit_price, 'numeric')
            THEN unit_price::NUMERIC
            ELSE NULL
        END AS unit_price,

        CASE
            WHEN pg_input_is_valid(discount_pct, 'numeric')
            THEN discount_pct::NUMERIC
            ELSE NULL
        END AS discount_pct

    FROM staging.sales_details
),

deduplicated_sales AS (
    SELECT DISTINCT ON (
        order_id,
        product_id,
        quantity,
        unit_price,
        discount_pct
    )
        *
    FROM valid_sales
    ORDER BY
        order_id,
        product_id,
        quantity,
        unit_price,
        discount_pct,
        line_id
)

SELECT
    ds.line_id,
    ds.order_id,
    vo.customer_id,
    ds.product_id,
    vo.store_id,
    vo.order_date,
    ds.quantity,
    ds.unit_price,
    ds.discount_pct,

    ROUND(
        (
            ds.quantity * ds.unit_price *
            (1 - ds.discount_pct / 100.0)
        )::NUMERIC,
        2
    ) AS revenue

FROM deduplicated_sales ds

JOIN valid_orders vo
    ON ds.order_id = vo.order_id

WHERE vo.order_date IS NOT NULL
  AND ds.quantity > 0
  AND ds.unit_price > 0
  AND ds.discount_pct BETWEEN 0 AND 100;


-- 2. CREATE INDEXES ON ANALYTICS TABLE

CREATE INDEX idx_analytics_sales_product
ON analytics_sales(product_id);

CREATE INDEX idx_analytics_sales_customer
ON analytics_sales(customer_id);

CREATE INDEX idx_analytics_sales_date
ON analytics_sales(order_date);

CREATE INDEX idx_analytics_sales_order
ON analytics_sales(order_id);

CREATE INDEX idx_analytics_sales_store
ON analytics_sales(store_id);

ANALYZE analytics_sales;


-- 3. MONTHLY REVENUE ANALYSIS

SELECT
    DATE_TRUNC('month', order_date)::DATE AS month,
    ROUND(SUM(revenue), 2) AS monthly_revenue
FROM analytics_sales
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;


-- 4. TOP 10 BEST-SELLING PRODUCTS

SELECT
    p.product_id,
    p.product_name,
    SUM(s.quantity) AS total_quantity_sold,
    ROUND(SUM(s.revenue), 2) AS total_revenue
FROM analytics_sales s
JOIN staging.products p
    ON s.product_id = p.product_id
GROUP BY
    p.product_id,
    p.product_name
ORDER BY total_quantity_sold DESC
LIMIT 10;


-- 5. TOP 3 PRODUCTS BY CATEGORY

WITH product_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        SUM(s.quantity) AS total_quantity_sold,
        SUM(s.revenue) AS total_revenue
    FROM analytics_sales s
    JOIN staging.products p
        ON s.product_id = p.product_id
    GROUP BY
        p.category,
        p.product_id,
        p.product_name
),

ranked_products AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY category
            ORDER BY total_quantity_sold DESC
        ) AS product_rank
    FROM product_sales
)

SELECT
    category,
    product_id,
    product_name,
    total_quantity_sold,
    ROUND(total_revenue, 2) AS total_revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 3
ORDER BY category, product_rank;


-- 6. CUSTOMER PURCHASE RANKINGS

SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_spending,

    RANK() OVER (
        ORDER BY SUM(revenue) DESC
    ) AS customer_rank

FROM analytics_sales

WHERE customer_id IS NOT NULL
  AND TRIM(customer_id) <> ''

GROUP BY customer_id
ORDER BY customer_rank
LIMIT 20;


-- 7. MONTH-OVER-MONTH REVENUE GROWTH

WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month,
        SUM(revenue) AS revenue
    FROM analytics_sales
    GROUP BY DATE_TRUNC('month', order_date)
),

revenue_comparison AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_month_revenue
    FROM monthly_revenue
)

SELECT
    month,
    ROUND(revenue, 2) AS current_month_revenue,
    ROUND(previous_month_revenue, 2)
        AS previous_month_revenue,

    ROUND(
        (
            (revenue - previous_month_revenue)
            / NULLIF(previous_month_revenue, 0)
        ) * 100,
        2
    ) AS growth_percentage

FROM revenue_comparison
ORDER BY month;


-- 8. RUNNING TOTAL OF REVENUE

WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month,
        SUM(revenue) AS revenue
    FROM analytics_sales
    GROUP BY DATE_TRUNC('month', order_date)
)

SELECT
    month,
    ROUND(revenue, 2) AS monthly_revenue,

    ROUND(
        SUM(revenue) OVER (
            ORDER BY month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ),
        2
    ) AS running_total

FROM monthly_revenue
ORDER BY month;


-- 9. REVENUE BY STORE

SELECT
    st.store_id,
    st.store_name,
    st.store_type,
    st.region,
    ROUND(SUM(s.revenue), 2) AS total_revenue,
    SUM(s.quantity) AS total_quantity_sold

FROM analytics_sales s

JOIN staging.stores st
    ON s.store_id = st.store_id

GROUP BY
    st.store_id,
    st.store_name,
    st.store_type,
    st.region

ORDER BY total_revenue DESC;


-- 10. REVENUE BY REGION

SELECT
    st.region,
    ROUND(SUM(s.revenue), 2) AS total_revenue,
    COUNT(DISTINCT s.order_id) AS total_orders

FROM analytics_sales s

JOIN staging.stores st
    ON s.store_id = st.store_id

GROUP BY st.region
ORDER BY total_revenue DESC;


-- 11. REVENUE BY PRODUCT CATEGORY

SELECT
    p.category,
    SUM(s.quantity) AS total_quantity_sold,
    ROUND(SUM(s.revenue), 2) AS total_revenue

FROM analytics_sales s

JOIN staging.products p
    ON s.product_id = p.product_id

GROUP BY p.category
ORDER BY total_revenue DESC;


-- 12. CUSTOMER ORDER FREQUENCY

SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_spending,

    ROUND(
        SUM(revenue) /
        NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value

FROM analytics_sales

WHERE customer_id IS NOT NULL
  AND TRIM(customer_id) <> ''

GROUP BY customer_id
ORDER BY total_orders DESC
LIMIT 20;


-- 13. REVENUE BY PAYMENT METHOD

SELECT
    o.payment_method,
    COUNT(DISTINCT s.order_id) AS total_orders,
    ROUND(SUM(s.revenue), 2) AS total_revenue

FROM analytics_sales s

JOIN staging.orders o
    ON s.order_id = o.order_id

GROUP BY o.payment_method
ORDER BY total_revenue DESC;


-- 14. QUERY PERFORMANCE BEFORE INDEXING

EXPLAIN ANALYZE
SELECT
    order_id,
    customer_id,
    store_id,
    order_date
FROM staging.orders
WHERE customer_id = (
    SELECT customer_id
    FROM staging.orders
    WHERE customer_id IS NOT NULL
      AND TRIM(customer_id) <> ''
    ORDER BY customer_id
    LIMIT 1
);


-- 15. CREATE INDEXES ON STAGING TABLES

CREATE INDEX IF NOT EXISTS idx_orders_customer_id
ON staging.orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_order_id
ON staging.orders(order_id);

CREATE INDEX IF NOT EXISTS idx_sales_order_id
ON staging.sales_details(order_id);

CREATE INDEX IF NOT EXISTS idx_sales_product_id
ON staging.sales_details(product_id);

CREATE INDEX IF NOT EXISTS idx_orders_store_id
ON staging.orders(store_id);


-- 16. UPDATE TABLE STATISTICS

ANALYZE staging.customers;
ANALYZE staging.products;
ANALYZE staging.stores;
ANALYZE staging.orders;
ANALYZE staging.sales_details;


-- 17. QUERY PERFORMANCE AFTER INDEXING

EXPLAIN ANALYZE
SELECT
    order_id,
    customer_id,
    store_id,
    order_date
FROM staging.orders
WHERE customer_id = (
    SELECT customer_id
    FROM staging.orders
    WHERE customer_id IS NOT NULL
      AND TRIM(customer_id) <> ''
    ORDER BY customer_id
    LIMIT 1
);


-- =========================================
-- END OF ADVANCED SQL QUERIES
-- =========================================
-- ==========================================
-- PERFORMANCE TEST 2: CUSTOMERS CITY INDEX
-- ==========================================

-- BEFORE INDEX:
-- Execution Time: 31.518 ms
-- Scan Type: Sequential Scan

-- CREATE INDEX:
CREATE INDEX idx_customers_city
ON staging.customers(city);

ANALYZE staging.customers;

-- AFTER INDEX:
-- Execution Time: 3.846 ms
-- Scan Type: Index Only Scan

-- PERFORMANCE IMPROVEMENT: 87.8%
-- QUERY IS APPROXIMATELY 8.2 TIMES FASTER.


-- ==========================================
-- PERFORMANCE TEST 1: ORDERS CUSTOMER INDEX
-- ==========================================

-- BEFORE INDEX:
-- Execution Time: 267.797 ms
-- Scan Type: Parallel Sequential Scan

-- AFTER INDEX:
-- Execution Time: 0.407 ms
-- Scan Type: Bitmap Index Scan

-- PERFORMANCE IMPROVEMENT: 99.85%
-- APPROXIMATELY 657 TIMES FASTER.