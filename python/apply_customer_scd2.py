import os
import argparse
import json
import pandas as pd
import psycopg2
from io import StringIO
from getpass import getpass
from datetime import datetime


parser = argparse.ArgumentParser(
    description="Apply SCD Type 2 customer updates"
)

parser.add_argument(
    "--date",
    type=str,
    default="2026-12-26"
)

args = parser.parse_args()

try:
    batch_date = datetime.strptime(args.date, "%Y-%m-%d").date()
except ValueError:
    raise ValueError("Invalid date. Use YYYY-MM-DD.")


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "incremental",
    f"batch_{batch_date.strftime('%Y%m%d')}",
    "customer_updates.csv"
)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)


updates = pd.read_csv(INPUT_FILE, dtype=str)

required_columns = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "city",
    "region",
    "segment",
    "registration_date",
    "previous_city",
    "effective_from"
]

missing = set(required_columns) - set(updates.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

if updates["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer IDs found in update file.")


DB_CONFIG = {
    "host": "localhost",
    "database": "retail_db",
    "user": "postgres",
    "password": os.environ.get("PGPASSWORD") or getpass(
        "PostgreSQL password: "
    ),
    "port": 5432
}


connection = None
cursor = None

result = {
    "records_processed": 0,
    "records_inserted": 0,
    "records_updated": 0
}


try:
    print("SCD TYPE 2 UPDATE STARTED")
    print("Batch date:", batch_date)

    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TEMP TABLE temp_customer_updates (
            customer_id TEXT,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            city TEXT,
            region TEXT,
            segment TEXT,
            registration_date DATE,
            previous_city TEXT,
            effective_from DATE
        ) ON COMMIT DROP;
    """)

    buffer = StringIO()

    updates[required_columns].to_csv(
        buffer,
        index=False,
        header=True,
        na_rep=""
    )

    buffer.seek(0)

    cursor.copy_expert("""
        COPY temp_customer_updates (
            customer_id,
            first_name,
            last_name,
            email,
            phone,
            city,
            region,
            segment,
            registration_date,
            previous_city,
            effective_from
        )
        FROM STDIN
        WITH (FORMAT CSV, HEADER TRUE, NULL '');
    """, buffer)

    # Lock current customer records during processing.
    cursor.execute("""
        SELECT c.customer_key
        FROM gold.dim_customers c
        JOIN temp_customer_updates u
          ON c.customer_id = u.customer_id
        WHERE c.is_current = TRUE
        FOR UPDATE;
    """)

    # Classify pending, already-applied and invalid updates.
    cursor.execute("""
        SELECT
            COUNT(*) FILTER (
                WHERE c.city IS NOT DISTINCT FROM u.previous_city
                  AND c.effective_from < u.effective_from
            ),
            COUNT(*) FILTER (
                WHERE c.city IS NOT DISTINCT FROM u.city
                  AND c.effective_from = u.effective_from
            ),
            COUNT(*) FILTER (
                WHERE c.customer_key IS NULL
                   OR NOT (
                       (
                           c.city IS NOT DISTINCT FROM u.previous_city
                           AND c.effective_from < u.effective_from
                       )
                       OR
                       (
                           c.city IS NOT DISTINCT FROM u.city
                           AND c.effective_from = u.effective_from
                       )
                   )
            )
        FROM temp_customer_updates u
        LEFT JOIN gold.dim_customers c
          ON c.customer_id = u.customer_id
         AND c.is_current = TRUE;
    """)

    pending_count, already_applied_count, invalid_count = cursor.fetchone()

    if invalid_count > 0:
        raise ValueError(
            f"{invalid_count} customer updates failed validation."
        )

    if pending_count == 0:

        print("\nThis batch has already been applied.")
        print("No duplicate records inserted.")

    else:

        # Close previous customer versions.
        cursor.execute("""
            UPDATE gold.dim_customers c
            SET
                effective_to = u.effective_from - 1,
                is_current = FALSE
            FROM temp_customer_updates u
            WHERE c.customer_id = u.customer_id
              AND c.is_current = TRUE
              AND c.city IS NOT DISTINCT FROM u.previous_city
              AND c.effective_from < u.effective_from;
        """)

        closed_count = cursor.rowcount

        # Insert new current customer versions.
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
                registration_date,
                effective_from,
                effective_to,
                is_current
            )
            SELECT
                u.customer_id,
                u.first_name,
                u.last_name,
                u.email,
                u.phone,
                u.city,
                u.region,
                u.segment,
                u.registration_date,
                u.effective_from,
                NULL,
                TRUE
            FROM temp_customer_updates u
            WHERE EXISTS (
                SELECT 1
                FROM gold.dim_customers c
                WHERE c.customer_id = u.customer_id
                  AND c.is_current = FALSE
                  AND c.city IS NOT DISTINCT FROM u.previous_city
                  AND c.effective_to = u.effective_from - 1
            )
            AND NOT EXISTS (
                SELECT 1
                FROM gold.dim_customers c
                WHERE c.customer_id = u.customer_id
                  AND c.is_current = TRUE
            );
        """)

        inserted_count = cursor.rowcount

        if closed_count != pending_count or inserted_count != pending_count:
            raise ValueError(
                "SCD Type 2 counts do not match. Transaction rolled back."
            )

        result["records_processed"] = pending_count
        result["records_inserted"] = inserted_count
        result["records_updated"] = closed_count

    connection.commit()

    print("\n========== SCD TYPE 2 SUMMARY ==========")
    print("Customers in batch:", len(updates))
    print("Already applied:", already_applied_count)
    print("Old records closed:", result["records_updated"])
    print("New records inserted:", result["records_inserted"])
    print("SCD Type 2 completed successfully!")

    print("AUDIT_COUNTS:" + json.dumps(result))


except Exception as error:

    if connection:
        connection.rollback()

    print("\nERROR:", error)
    raise

finally:

    if cursor:
        cursor.close()

    if connection:
        connection.close()