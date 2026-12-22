import os
import json
import csv
import psycopg2


# ==========================================
# DATABASE CONNECTION DETAILS
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "database": "retail_db",
    "user": "postgres",
    "password": "ann2006",
    "port": "5432"
}


# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_DIR = os.path.join(
    BASE_DIR, "data", "source"
)

MANIFEST_FILE = os.path.join(
    DATA_DIR, "_manifest.json"
)


# ==========================================
# TABLE AND CSV DETAILS
# ==========================================

TABLES = {
    "customers": [
        "customer_id",
        "first_name",
        "last_name",
        "email",
        "phone",
        "city",
        "region",
        "segment",
        "registration_date"
    ],

    "products": [
        "product_id",
        "product_name",
        "category",
        "sub_category",
        "brand",
        "unit_price",
        "unit_cost"
    ],

    "stores": [
        "store_id",
        "store_name",
        "city",
        "region",
        "store_type",
        "opened_date"
    ],

    "orders": [
        "order_id",
        "customer_id",
        "store_id",
        "order_date",
        "channel",
        "payment_method"
    ],

    "sales_details": [
        "line_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct"
    ]
}


# ==========================================
# LOAD MANIFEST
# ==========================================

print("Reading manifest...")

with open(MANIFEST_FILE, "r") as file:
    manifest = json.load(file)

expected_counts = manifest["row_counts"]

print("Manifest loaded successfully!")


# ==========================================
# VERIFY CSV ROW COUNTS
# ==========================================

def count_csv_rows(file_path):

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.reader(file)
        next(reader, None)

        return sum(1 for row in reader)


print("\nVerifying CSV files...")

for table_name in TABLES:

    csv_file = os.path.join(
        DATA_DIR,
        table_name + ".csv"
    )

    actual_count = count_csv_rows(csv_file)

    expected_count = expected_counts[table_name]

    print(
        table_name,
        "- Expected:",
        expected_count,
        "| Actual:",
        actual_count
    )

    if actual_count != expected_count:
        raise ValueError(
            f"Row count mismatch in {table_name}!"
        )

print("\nAll CSV row counts verified!")


# ==========================================
# CONNECT TO POSTGRESQL
# ==========================================

print("\nConnecting to PostgreSQL...")

connection = psycopg2.connect(**DB_CONFIG)

cursor = connection.cursor()

print("Database connected successfully!")


# ==========================================
# LOAD CSV FILES INTO STAGING TABLES
# ==========================================

try:

    cursor.execute("""
        TRUNCATE TABLE
            staging.sales_details,
            staging.orders,
            staging.products,
            staging.stores,
            staging.customers;
    """)

    print("\nLoading CSV files...")

    for table_name, columns in TABLES.items():

        csv_file = os.path.join(
            DATA_DIR,
            table_name + ".csv"
        )

        column_names = ", ".join(columns)

        copy_query = f"""
            COPY staging.{table_name} ({column_names})
            FROM STDIN
            WITH (FORMAT CSV, HEADER TRUE);
        """

        with open(
            csv_file,
            "r",
            encoding="utf-8"
        ) as file:

            cursor.copy_expert(copy_query, file)

        print(table_name, "loaded successfully!")


    # ======================================
    # VERIFY DATABASE ROW COUNTS
    # ======================================

    print("\nVerifying PostgreSQL row counts...")

    for table_name in TABLES:

        cursor.execute(
            f"SELECT COUNT(*) FROM staging.{table_name};"
        )

        actual_count = cursor.fetchone()[0]

        expected_count = expected_counts[table_name]

        print(
            table_name,
            "- Expected:",
            expected_count,
            "| Loaded:",
            actual_count
        )

        if actual_count != expected_count:
            raise ValueError(
                f"Database row count mismatch in {table_name}!"
            )

    connection.commit()

    print("\n================================")
    print("DATA INGESTION COMPLETED!")
    print("All CSV files loaded successfully.")
    print("================================")


except Exception as error:

    connection.rollback()

    print("\nERROR OCCURRED:")
    print(error)

    print("Database changes rolled back.")


finally:

    cursor.close()
    connection.close()

    print("\nDatabase connection closed.")