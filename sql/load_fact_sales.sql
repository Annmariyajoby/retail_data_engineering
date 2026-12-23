INSERT INTO gold.fact_sales (
    line_id,
    order_id,
    customer_key,
    product_key,
    store_key,
    date_key,
    quantity,
    unit_price,
    discount_pct,
    gross_revenue,
    discount_amount,
    net_revenue
)
SELECT
    sd.line_id,
    sd.order_id,
    dc.customer_key,
    dp.product_key,
    ds.store_key,
    TO_CHAR(o.order_date::DATE, 'YYYYMMDD')::INTEGER,
    sd.quantity::INTEGER,
    sd.unit_price::NUMERIC,
    sd.discount_pct::NUMERIC,

    (sd.quantity::NUMERIC * sd.unit_price::NUMERIC),

    (
        sd.quantity::NUMERIC *
        sd.unit_price::NUMERIC *
        sd.discount_pct::NUMERIC / 100
    ),

    (
        sd.quantity::NUMERIC *
        sd.unit_price::NUMERIC *
        (1 - sd.discount_pct::NUMERIC / 100)
    )

FROM staging.sales_details sd

JOIN staging.orders o
    ON sd.order_id = o.order_id

JOIN gold.dim_customers dc
    ON o.customer_id = dc.customer_id

JOIN gold.dim_products dp
    ON sd.product_id = dp.product_id

JOIN gold.dim_stores ds
    ON o.store_id = ds.store_id

JOIN gold.dim_date dd
    ON o.order_date::DATE = dd.full_date

ON CONFLICT (line_id) DO NOTHING;