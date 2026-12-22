# =========================================
# RETAIL DATA PLATFORM
# GOLD LAYER DATA LOADING
# =========================================

import os
import pandas as pd
import psycopg2
from io import StringIO
from getpass import getpass

# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SILVER_DIR = os.path.join(BASE_DIR, "data", "silver")

# =========================================
# 2. DATABASE CONNECTION
# =========================================

DB_CONFIG = {
    "host": "localhost",
    "database": "retail_db",
    "user": "postgres",
    "password": os.environ.get("PGPASSWORD") or getpass("PostgreSQL password: "),
    "port": "5432"
}

# =========================================
# 3. CONNECT TO DATABASE
# =========================================

connection = None
cursor = None

try:

    print("GOLD DATA LOADING STARTED")

    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()

    # =====================================
    # 4. LOAD SILVER PARQUET FILES
    # =====================================

    print("Loading Silver datasets...")

    customers = pd.read_parquet(
        os.path.join(SILVER_DIR, "customers.parquet")
    )

    products = pd.read_parquet(
        os.path.join(SILVER_DIR, "products.parquet")
    )

    stores = pd.read_parquet(
        os.path.join(SILVER_DIR, "stores.parquet")
    )

    orders = pd.read_parquet(
        os.path.join(SILVER_DIR, "orders.parquet")
    )

    sales = pd.read_parquet(
        os.path.join(SILVER_DIR, "sales_details.parquet")
    )

    print("Silver datasets loaded successfully")

    # =====================================
    # 5. CREATE TEMPORARY TABLES
    # =====================================

    cursor.execute("""
        CREATE TEMP TABLE temp_customers (
            customer_id TEXT,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            city TEXT,
            region TEXT,
            segment TEXT,
            registration_date TEXT
        ) ON COMMIT DROP;

        CREATE TEMP TABLE temp_products (
            product_id TEXT,
            product_name TEXT,
            category TEXT,
            sub_category TEXT,
            brand TEXT,
            unit_price TEXT,
            unit_cost TEXT
        ) ON COMMIT DROP;

        CREATE TEMP TABLE temp_stores (
            store_id TEXT,
            store_name TEXT,
            city TEXT,
            region TEXT,
            store_type TEXT,
            opened_date TEXT
        ) ON COMMIT DROP;

        CREATE TEMP TABLE temp_orders (
            order_id TEXT,
            customer_id TEXT,
            store_id TEXT,
            order_date TEXT,
            channel TEXT,
            payment_method TEXT
        ) ON COMMIT DROP;

        CREATE TEMP TABLE temp_sales (
            line_id TEXT,
            order_id TEXT,
            product_id TEXT,
            quantity TEXT,
            unit_price TEXT,
            discount_pct TEXT
        ) ON COMMIT DROP;
    """)

    # =====================================
    # 6. COPY DATA INTO TEMPORARY TABLES
    # =====================================

    def copy_dataframe(dataframe, table_name, columns):

        buffer = StringIO()

        dataframe[columns].to_csv(
            buffer,
            index=False,
            header=True,
            na_rep="",
            date_format="%Y-%m-%d"
        )

        buffer.seek(0)

        column_names = ", ".join(columns)

        copy_query = f"""
            COPY {table_name} ({column_names})
            FROM STDIN
            WITH (FORMAT CSV, HEADER TRUE, NULL '');
        """

        cursor.copy_expert(copy_query, buffer)

        print(f"{table_name} loaded: {len(dataframe)} rows")

    copy_dataframe(
        customers,
        "temp_customers",
        [
            "customer_id", "first_name", "last_name",
            "email", "phone", "city", "region",
            "segment", "registration_date"
        ]
    )

    copy_dataframe(
        products,
        "temp_products",
        [
            "product_id", "product_name", "category",
            "sub_category", "brand", "unit_price", "unit_cost"
        ]
    )

    copy_dataframe(
        stores,
        "temp_stores",
        [
            "store_id", "store_name", "city",
            "region", "store_type", "opened_date"
        ]
    )

    copy_dataframe(
        orders,
        "temp_orders",
        [
            "order_id", "customer_id", "store_id",
            "order_date", "channel", "payment_method"
        ]
    )

    copy_dataframe(
        sales,
        "temp_sales",
        [
            "line_id", "order_id", "product_id",
            "quantity", "unit_price", "discount_pct"
        ]
    )

    # =====================================
    # 7. CLEAR EXISTING GOLD DATA
    # =====================================

    print("Preparing Gold tables...")

    cursor.execute("""
        TRUNCATE TABLE
            gold.fact_sales,
            gold.dim_customers,
            gold.dim_products,
            gold.dim_stores
        RESTART IDENTITY;
    """)

    # =====================================
    # 8. LOAD CUSTOMER DIMENSION
    # =====================================

    cursor.execute("""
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
        SELECT
            customer_id,
            first_name,
            last_name,
            email,
            phone,
            city,
            region,
            segment,
            NULLIF(registration_date, '')::DATE
        FROM temp_customers;
    """)

    print("Customer dimension loaded")

    # =====================================
    # 9. LOAD PRODUCT DIMENSION
    # =====================================

    cursor.execute("""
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
            product_id,
            product_name,
            category,
            sub_category,
            brand,
            unit_price::NUMERIC,
            unit_cost::NUMERIC
        FROM temp_products;
    """)

    print("Product dimension loaded")

    # =====================================
    # 10. LOAD STORE DIMENSION
    # =====================================

    cursor.execute("""
        INSERT INTO gold.dim_stores (
            store_id,
            store_name,
            city,
            region,
            store_type,
            opened_date
        )
        SELECT
            store_id,
            store_name,
            city,
            region,
            store_type,
            NULLIF(opened_date, '')::DATE
        FROM temp_stores;
    """)

    print("Store dimension loaded")

    # =====================================
    # 11. LOAD FACT SALES TABLE
    # =====================================

    print("Loading fact sales...")

    cursor.execute("""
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

            TO_CHAR(o.order_date::DATE, 'YYYYMMDD')::INTEGER,

            s.quantity::INTEGER,
            s.unit_price::NUMERIC,
            s.discount_pct::NUMERIC,

            ROUND(
                s.quantity::NUMERIC * s.unit_price::NUMERIC,
                2
            ),

            ROUND(
                s.quantity::NUMERIC * s.unit_price::NUMERIC
                * s.discount_pct::NUMERIC / 100,
                2
            ),

            ROUND(
                s.quantity::NUMERIC * s.unit_price::NUMERIC
                * (1 - s.discount_pct::NUMERIC / 100),
                2
            )

        FROM temp_sales s

        JOIN temp_orders o
            ON s.order_id = o.order_id

        JOIN gold.dim_customers c
            ON o.customer_id = c.customer_id

        JOIN gold.dim_products p
            ON s.product_id = p.product_id

        JOIN gold.dim_stores st
            ON o.store_id = st.store_id

        JOIN gold.dim_date d
            ON d.date_key =
                TO_CHAR(o.order_date::DATE, 'YYYYMMDD')::INTEGER

        WHERE s.quantity::INTEGER > 0
          AND s.unit_price::NUMERIC > 0
          AND s.discount_pct::NUMERIC BETWEEN 0 AND 100;
    """)

    print("Fact sales loaded")

    # =====================================
    # 12. VERIFY GOLD TABLES
    # =====================================

    print("\n========== GOLD LAYER SUMMARY ==========")

    tables = [
        "dim_customers",
        "dim_products",
        "dim_stores",
        "dim_date",
        "fact_sales"
    ]

    for table in tables:

        cursor.execute(
            f"SELECT COUNT(*) FROM gold.{table};"
        )

        count = cursor.fetchone()[0]

        print(f"{table}: {count} rows")

    # =====================================
    # 13. VERIFY REVENUE
    # =====================================

    cursor.execute("""
        SELECT
            ROUND(SUM(net_revenue), 2)
        FROM gold.fact_sales;
    """)

    total_revenue = cursor.fetchone()[0]

    print("\nTotal Net Revenue:", total_revenue)

    # =====================================
    # 14. COMMIT TRANSACTION
    # =====================================

    connection.commit()

    print("\nGOLD DATA LOADING COMPLETED SUCCESSFULLY!")

except Exception as error:

    if connection:
        connection.rollback()

    print("\nERROR:", error)

finally:

    if cursor:
        cursor.close()

    if connection:
        connection.close()