
import os
import sys
import getpass
import pandas as pd
import psycopg2

from psycopg2.extras import execute_values


PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SILVER_DIR = os.path.join(PROJECT_DIR, "data", "silver")

DB_CONFIG = {
    "host": "localhost",
    "database": "retail_db",
    "user": "postgres",
    "password": os.environ.get("PGPASSWORD")
}

PAGE_SIZE = 10000


def get_connection():
    if not DB_CONFIG["password"]:
        DB_CONFIG["password"] = getpass.getpass(
            "Enter PostgreSQL password: "
        )

    return psycopg2.connect(**DB_CONFIG)


def load_parquet(filename):
    path = os.path.join(SILVER_DIR, filename)

    if not os.path.exists(path):
        raise FileNotFoundError(f"Silver file not found: {path}")

    df = pd.read_parquet(path)

    if df.empty:
        raise ValueError(f"Silver file is empty: {filename}")

    return df


def get_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column

    raise ValueError(
        f"Required column not found: {candidates}. "
        f"Available columns: {list(df.columns)}"
    )


def clean_value(value):
    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.date()

    return value


def insert_dimensions(conn, customers, products, stores):

    print("\nLoading PRODUCT dimension...")

    product_rows = [
        (
            str(row.product_id),
            row.product_name,
            row.category,
            row.sub_category,
            row.brand,
            float(row.unit_price),
            float(row.unit_cost)
        )
        for row in products.itertuples(index=False)
    ]

    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO gold.dim_products (
                product_id,
                product_name,
                category,
                sub_category,
                brand,
                unit_price,
                unit_cost
            )
            SELECT
                v.product_id,
                v.product_name,
                v.category,
                v.sub_category,
                v.brand,
                v.unit_price,
                v.unit_cost
            FROM (VALUES %s) AS v(
                product_id,
                product_name,
                category,
                sub_category,
                brand,
                unit_price,
                unit_cost
            )
            WHERE NOT EXISTS (
                SELECT 1
                FROM gold.dim_products p
                WHERE p.product_id = v.product_id
            );
            """,
            product_rows,
            page_size=PAGE_SIZE
        )

        print("Products inserted:", cur.rowcount)

    print("\nLoading STORE dimension...")

    store_rows = [
        (
            str(row.store_id),
            row.store_name,
            row.city,
            row.region,
            row.store_type,
            clean_value(row.opened_date)
        )
        for row in stores.itertuples(index=False)
    ]

    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO gold.dim_stores (
                store_id,
                store_name,
                city,
                region,
                store_type,
                opened_date
            )
            SELECT
                v.store_id,
                v.store_name,
                v.city,
                v.region,
                v.store_type,
                v.opened_date
            FROM (VALUES %s) AS v(
                store_id,
                store_name,
                city,
                region,
                store_type,
                opened_date
            )
            WHERE NOT EXISTS (
                SELECT 1
                FROM gold.dim_stores s
                WHERE s.store_id = v.store_id
            );
            """,
            store_rows,
            page_size=PAGE_SIZE
        )

        print("Stores inserted:", cur.rowcount)

    print("\nLoading CUSTOMER dimension...")

    customer_rows = [
        (
            str(row.customer_id),
            row.first_name,
            row.last_name,
            row.email,
            row.phone,
            row.city,
            row.region,
            row.segment,
            clean_value(row.registration_date)
        )
        for row in customers.itertuples(index=False)
    ]

    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO gold.dim_customers (
                customer_id,
                first_name,
                last_name,
                email,
                phone,
                city,
                region,
                segment,
                registration_date,
                effective_from,
                effective_to,
                is_current
            )
            SELECT
                v.customer_id,
                v.first_name,
                v.last_name,
                v.email,
                v.phone,
                v.city,
                v.region,
                v.segment,
                v.registration_date,
                v.registration_date,
                DATE '9999-12-31',
                TRUE
            FROM (VALUES %s) AS v(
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
            WHERE NOT EXISTS (
                SELECT 1
                FROM gold.dim_customers c
                WHERE c.customer_id = v.customer_id
            );
            """,
            customer_rows,
            page_size=PAGE_SIZE
        )

        print("New customers inserted:", cur.rowcount)

    print("\nDIMENSIONS LOADED SUCCESSFULLY!")


def load_fact_sales(conn, orders, sales):

    print("\nPreparing FACT SALES data...")

    order_id = get_column(orders, ["order_id"])
    customer_id = get_column(orders, ["customer_id"])
    store_id = get_column(orders, ["store_id"])
    order_date = get_column(orders, ["order_date"])

    line_id = get_column(sales, ["line_id"])
    sales_order_id = get_column(sales, ["order_id"])
    product_id = get_column(sales, ["product_id"])
    quantity = get_column(sales, ["quantity"])
    unit_price = get_column(sales, ["unit_price"])
    discount_pct = get_column(sales, ["discount_pct"])
    revenue = get_column(sales, ["revenue"])

    order_rows = [
        (
            str(row[order_id]),
            str(row[customer_id]),
            str(row[store_id]),
            clean_value(row[order_date])
        )
        for _, row in orders.iterrows()
    ]

    sales_rows = [
        (
            str(row[line_id]),
            str(row[sales_order_id]),
            str(row[product_id]),
            int(row[quantity]),
            float(row[unit_price]),
            float(row[discount_pct]),
            float(row[revenue])
        )
        for _, row in sales.iterrows()
    ]

    print("Orders prepared:", len(order_rows))
    print("Sales lines prepared:", len(sales_rows))

    with conn.cursor() as cur:

        cur.execute("""
            CREATE TEMP TABLE temp_orders (
                order_id TEXT,
                customer_id TEXT,
                store_id TEXT,
                order_date DATE
            ) ON COMMIT DROP;
        """)

        cur.execute("""
            CREATE TEMP TABLE temp_sales (
                line_id TEXT,
                order_id TEXT,
                product_id TEXT,
                quantity INTEGER,
                unit_price NUMERIC,
                discount_pct NUMERIC,
                revenue NUMERIC
            ) ON COMMIT DROP;
        """)

        print("\nLoading temporary order data...")

        execute_values(
            cur,
            "INSERT INTO temp_orders VALUES %s",
            order_rows,
            page_size=PAGE_SIZE
        )

        print("Loading temporary sales data...")

        execute_values(
            cur,
            "INSERT INTO temp_sales VALUES %s",
            sales_rows,
            page_size=PAGE_SIZE
        )

        print("\nLoading FACT SALES...")

        cur.execute("""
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
                s.line_id,
                s.order_id,
                c.customer_key,
                p.product_key,
                st.store_key,
                d.date_key,
                s.quantity,
                s.unit_price,
                s.discount_pct,

                ROUND(
                    s.quantity * s.unit_price,
                    2
                ) AS gross_revenue,

                ROUND(
                    ROUND(s.quantity * s.unit_price, 2) - s.revenue,
                    2
                ) AS discount_amount,

                s.revenue AS net_revenue

            FROM temp_sales s

            JOIN temp_orders o
                ON o.order_id = s.order_id

            JOIN gold.dim_customers c
                ON c.customer_id = o.customer_id
                AND o.order_date >= c.effective_from
                AND (
                    o.order_date <= c.effective_to
                    OR c.effective_to IS NULL
                )

            JOIN gold.dim_products p
                ON p.product_id = s.product_id

            JOIN gold.dim_stores st
                ON st.store_id = o.store_id

            JOIN gold.dim_date d
                ON d.full_date = o.order_date

            WHERE NOT EXISTS (
                SELECT 1
                FROM gold.fact_sales f
                WHERE f.line_id = s.line_id
            );
        """)

        inserted = cur.rowcount

        print("Fact sales inserted:", inserted)

        cur.execute("""
            SELECT COUNT(*)
            FROM temp_sales s

            JOIN temp_orders o
                ON o.order_id = s.order_id

            JOIN gold.dim_customers c
                ON c.customer_id = o.customer_id
                AND o.order_date >= c.effective_from
                AND (
                    o.order_date <= c.effective_to
                    OR c.effective_to IS NULL
                )

            JOIN gold.dim_products p
                ON p.product_id = s.product_id

            JOIN gold.dim_stores st
                ON st.store_id = o.store_id

            JOIN gold.dim_date d
                ON d.full_date = o.order_date;
        """)

        eligible = cur.fetchone()[0]

        print("Eligible sales lines:", eligible)
        print("Sales lines not eligible:", len(sales_rows) - eligible)

    return inserted


def main():

    conn = None

    try:
        print("\n" + "=" * 60)
        print("BRIGHTCART SILVER TO GOLD PIPELINE")
        print("=" * 60)

        print("\nReading Silver Parquet files...")

        customers = load_parquet("customers.parquet")
        products = load_parquet("products.parquet")
        stores = load_parquet("stores.parquet")
        orders = load_parquet("orders.parquet")
        sales = load_parquet("sales_details.parquet")

        print("\nSilver data loaded successfully.")

        print("\nSilver record counts:")
        print("Customers:", len(customers))
        print("Products:", len(products))
        print("Stores:", len(stores))
        print("Orders:", len(orders))
        print("Sales details:", len(sales))

        conn = get_connection()

        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    to_regclass('gold.dim_customers'),
                    to_regclass('gold.dim_products'),
                    to_regclass('gold.dim_stores'),
                    to_regclass('gold.dim_date'),
                    to_regclass('gold.fact_sales');
            """)

            tables = cur.fetchone()

            if any(table is None for table in tables):
                raise RuntimeError(
                    "One or more Gold tables are missing."
                )

        insert_dimensions(
            conn,
            customers,
            products,
            stores
        )

        inserted = load_fact_sales(
            conn,
            orders,
            sales
        )

        conn.commit()

        print("\n" + "=" * 60)
        print("SILVER TO GOLD COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print("New fact records inserted:", inserted)

    except Exception as error:

        if conn:
            conn.rollback()

        print("\n" + "=" * 60)
        print("SILVER TO GOLD FAILED")
        print("=" * 60)

        print("Error:", error)

        sys.exit(1)

    finally:

        if conn:
            conn.close()


if __name__ == "__main__":
    main()
