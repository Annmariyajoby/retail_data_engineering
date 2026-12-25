import pandas as pd
import numpy as np
import argparse
import os
import json
import psycopg2
from getpass import getpass


parser = argparse.ArgumentParser(
    description="BrightCart Incremental Data Generator"
)

parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--date", type=str, required=True)
parser.add_argument("--customers", type=int, default=200)

args = parser.parse_args()

batch_date = pd.to_datetime(
    args.date,
    format="%Y-%m-%d",
    errors="raise"
)

if args.customers <= 0:
    raise ValueError("Customer count must be greater than zero.")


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

try:
    print("\nConnecting to PostgreSQL Gold layer...")

    connection = psycopg2.connect(**DB_CONFIG)

    query = """
        SELECT
            customer_id,
            first_name,
            last_name,
            email,
            phone,
            city,
            region,
            segment,
            registration_date,
            effective_from
        FROM gold.dim_customers
        WHERE is_current = TRUE
        ORDER BY customer_id;
    """

    customers = pd.read_sql_query(
        query,
        connection
    )

finally:
    if connection:
        connection.close()


customers["customer_id"] = customers["customer_id"].astype(str)

customers = customers.drop_duplicates(
    subset=["customer_id"]
).reset_index(drop=True)


if len(customers) < args.customers:
    raise ValueError("Not enough current customers available.")


rng = np.random.default_rng(args.seed)

selected_indices = rng.choice(
    customers.index,
    size=args.customers,
    replace=False
)

updates = customers.loc[selected_indices].copy()

cities = [
    "Mumbai",
    "Delhi",
    "Kochi",
    "Chennai",
    "Bangalore"
]

updates["previous_city"] = updates["city"]

for index in updates.index:

    old_city = str(
        updates.loc[index, "city"]
    ).strip()

    available_cities = [
        city for city in cities
        if city.lower() != old_city.lower()
    ]

    new_city = rng.choice(available_cities)

    updates.loc[index, "city"] = new_city


updates["effective_from"] = batch_date.date()

updates = updates[
    [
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
]


output_dir = os.path.join(
    "data",
    "incremental",
    "batch_" + batch_date.strftime("%Y%m%d")
)
os.makedirs(output_dir, exist_ok=True)

output_file = os.path.join(
    output_dir,
    "customer_updates.csv"
)

updates.to_csv(
    output_file,
    index=False
)


manifest = {
    "batch_date": batch_date.strftime("%Y-%m-%d"),
    "batch_type": "incremental",
    "seed": args.seed,
    "customers_updated": len(updates),
    "source": "gold.dim_customers",
    "output_file": "customer_updates.csv"
}

manifest_file = os.path.join(
    output_dir,
    "_manifest.json"
)

with open(
    manifest_file,
    "w",
    encoding="utf-8"
) as file:
    json.dump(manifest, file, indent=4)


print("\n========== INCREMENTAL GENERATION ==========")
print("Batch date:", args.date)
print("Source: PostgreSQL Gold")
print("Customers updated:", len(updates))
print("Output folder:", output_dir)
print("CSV file:", output_file)
print("Manifest created successfully.")
print("\nINCREMENTAL DATA GENERATION COMPLETED!")