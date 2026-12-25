
import json
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timezone


# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"
QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"

SILVER_DIR.mkdir(parents=True, exist_ok=True)
QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)


# =========================================
# 2. FIND LATEST BRONZE BATCH
# =========================================

batches = sorted(
    [p for p in BRONZE_DIR.glob("batch_*") if p.is_dir()],
    key=lambda p: p.name
)

if not batches:
    raise FileNotFoundError("No Bronze batch found.")

BATCH_DIR = batches[-1]

with open(BATCH_DIR / "_batch_metadata.json", encoding="utf-8") as file:
    batch_metadata = json.load(file)

BATCH_ID = batch_metadata["batch_id"]

print("\n========== BRONZE TO SILVER STARTED ==========")
print("Batch ID:", BATCH_ID)


# =========================================
# 3. LOAD BRONZE DATA
# =========================================

def load_data(filename):
    path = BATCH_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing Bronze file: {filename}")

    return pd.read_csv(path, dtype=str)


customers = load_data("customers.csv")
products = load_data("products.csv")
stores = load_data("stores.csv")
orders = load_data("orders.csv")
sales = load_data("sales_details.csv")


# =========================================
# 4. TRACK DATA QUALITY
# =========================================

source_counts = {
    "customers": len(customers),
    "products": len(products),
    "stores": len(stores),
    "orders": len(orders),
    "sales_details": len(sales)
}

quarantine = {
    "customers": [],
    "products": [],
    "stores": [],
    "orders": [],
    "sales_details": []
}

duplicate_counts = {
    "customers": 0,
    "products": 0,
    "stores": 0,
    "orders": 0,
    "sales_details": 0
}


def reject_records(data, table, mask, reason):

    rejected = data.loc[mask].copy()

    if not rejected.empty:
        rejected["reject_reason"] = reason
        quarantine[table].append(rejected)


def remove_duplicates(data, table, subset):

    duplicate_mask = data.duplicated(
        subset=subset,
        keep="first"
    )

    duplicate_counts[table] += int(duplicate_mask.sum())

    return data.loc[~duplicate_mask].copy()


# =========================================
# 5. CLEAN CUSTOMERS
# =========================================

print("\nCleaning customers...")

customers["email"] = (
    customers["email"]
    .fillna("")
    .str.strip()
    .str.lower()
)

customers["city"] = (
    customers["city"]
    .fillna("")
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
    .str.title()
)

customers["registration_date"] = pd.to_datetime(
    customers["registration_date"],
    errors="coerce"
)

invalid_customers = (
    customers["customer_id"].isna()
    | customers["customer_id"].str.strip().eq("")
    | customers["email"].eq("")
    | customers["registration_date"].isna()
)

reject_records(
    customers,
    "customers",
    invalid_customers,
    "Missing customer ID, email or invalid registration date"
)

customers = customers.loc[~invalid_customers].copy()

customers = remove_duplicates(
    customers,
    "customers",
    ["email"]
)

customers["segment"] = (
    customers["segment"].str.strip().str.title()
)


# =========================================
# 6. CLEAN PRODUCTS
# =========================================

print("Cleaning products...")

products["unit_price"] = pd.to_numeric(
    products["unit_price"],
    errors="coerce"
)

products["unit_cost"] = pd.to_numeric(
    products["unit_cost"],
    errors="coerce"
)

products["product_name"] = products["product_name"].str.strip()
products["category"] = products["category"].str.strip().str.title()
products["sub_category"] = products["sub_category"].str.strip().str.title()
products["brand"] = products["brand"].str.strip()

invalid_products = (
    products["product_id"].isna()
    | products["product_id"].str.strip().eq("")
    | products["product_name"].isna()
    | products["product_name"].eq("")
    | products["unit_price"].isna()
    | products["unit_cost"].isna()
    | (products["unit_price"] <= 0)
    | (products["unit_cost"] <= 0)
)

reject_records(
    products,
    "products",
    invalid_products,
    "Missing or invalid product information or price"
)

products = products.loc[~invalid_products].copy()

products = remove_duplicates(
    products,
    "products",
    ["product_id"]
)


# =========================================
# 7. CLEAN STORES
# =========================================

print("Cleaning stores...")

stores["store_name"] = stores["store_name"].str.strip()

stores["city"] = (
    stores["city"]
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
    .str.title()
)

stores["region"] = stores["region"].str.strip().str.title()

stores["opened_date"] = pd.to_datetime(
    stores["opened_date"],
    errors="coerce"
)

invalid_stores = (
    stores["store_id"].isna()
    | stores["store_id"].str.strip().eq("")
    | stores["store_name"].isna()
    | stores["store_name"].eq("")
    | stores["opened_date"].isna()
)

reject_records(
    stores,
    "stores",
    invalid_stores,
    "Missing or invalid store information"
)

stores = stores.loc[~invalid_stores].copy()

stores = remove_duplicates(
    stores,
    "stores",
    ["store_id"]
)


# =========================================
# 8. CLEAN ORDERS
# =========================================

print("Cleaning orders...")

orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

valid_customer_ids = set(customers["customer_id"])
valid_store_ids = set(stores["store_id"])

invalid_orders = (
    orders["order_id"].isna()
    | orders["order_id"].str.strip().eq("")
    | orders["customer_id"].isna()
    | orders["store_id"].isna()
    | orders["order_date"].isna()
    | ~orders["customer_id"].isin(valid_customer_ids)
    | ~orders["store_id"].isin(valid_store_ids)
)

reject_records(
    orders,
    "orders",
    invalid_orders,
    "Missing customer/store ID, invalid reference or invalid order date"
)

orders = orders.loc[~invalid_orders].copy()

orders = remove_duplicates(
    orders,
    "orders",
    ["order_id"]
)

customer_dates = customers[
    ["customer_id", "registration_date"]
]

orders = orders.merge(
    customer_dates,
    on="customer_id",
    how="left"
)

orders_before_registration = (
    orders["order_date"] < orders["registration_date"]
)

reject_records(
    orders,
    "orders",
    orders_before_registration,
    "Order date is before customer registration date"
)

orders = orders.loc[~orders_before_registration].copy()

orders = orders.drop(columns=["registration_date"])


# =========================================
# 9. CLEAN SALES DETAILS
# =========================================

print("Cleaning sales details...")

sales["quantity"] = pd.to_numeric(
    sales["quantity"],
    errors="coerce"
)

sales["unit_price"] = pd.to_numeric(
    sales["unit_price"],
    errors="coerce"
)

sales["discount_pct"] = pd.to_numeric(
    sales["discount_pct"],
    errors="coerce"
)

valid_order_ids = set(orders["order_id"])
valid_product_ids = set(products["product_id"])

invalid_sales = (
    sales["line_id"].isna()
    | sales["line_id"].str.strip().eq("")
    | sales["order_id"].isna()
    | sales["product_id"].isna()
    | sales["quantity"].isna()
    | sales["unit_price"].isna()
    | sales["discount_pct"].isna()
    | (sales["quantity"] <= 0)
    | (sales["unit_price"] <= 0)
    | ~sales["discount_pct"].isin([0, 5, 10, 15, 20])
    | ~sales["order_id"].isin(valid_order_ids)
    | ~sales["product_id"].isin(valid_product_ids)
)

reject_records(
    sales,
    "sales_details",
    invalid_sales,
    "Missing or invalid sales data, quantity, price, discount or reference"
)

sales = sales.loc[~invalid_sales].copy()

product_prices = products[
    ["product_id", "unit_price"]
].rename(
    columns={"unit_price": "expected_unit_price"}
)

sales = sales.merge(
    product_prices,
    on="product_id",
    how="left"
)

wrong_prices = ~np.isclose(
    sales["unit_price"],
    sales["expected_unit_price"],
    rtol=0.000001,
    atol=0.01
)

reject_records(
    sales,
    "sales_details",
    wrong_prices,
    "Sales unit price does not match product price"
)

sales = sales.loc[~wrong_prices].copy()

sales = sales.drop(columns=["expected_unit_price"])

sales = remove_duplicates(
    sales,
    "sales_details",
    [
        "order_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct"
    ]
)

sales["revenue"] = (
    sales["quantity"]
    * sales["unit_price"]
    * (1 - sales["discount_pct"] / 100)
).round(2)


# =========================================
# 10. ADD DATA LINEAGE
# =========================================

ingested_at = batch_metadata["ingested_at"]

for table in [customers, products, stores, orders, sales]:

    table["batch_id"] = BATCH_ID
    table["ingested_at"] = ingested_at


# =========================================
# 11. SAVE SILVER PARQUET FILES
# =========================================

print("\nSaving Silver data...")

silver_data = {
    "customers": customers,
    "products": products,
    "stores": stores,
    "orders": orders,
    "sales_details": sales
}

for table_name, dataframe in silver_data.items():

    output_path = SILVER_DIR / f"{table_name}.parquet"

    dataframe.to_parquet(
        output_path,
        index=False
    )

    print(f"Saved: {table_name}.parquet")


# =========================================
# 12. SAVE QUARANTINE DATA
# =========================================

print("\nSaving rejected records...")

for table_name, rejected_groups in quarantine.items():

    if rejected_groups:

        rejected_data = pd.concat(
            rejected_groups,
            ignore_index=True
        )

    else:

        rejected_data = pd.DataFrame(
            columns=list(silver_data[table_name].columns)
            + ["reject_reason"]
        )

    output_path = (
        QUARANTINE_DIR / f"{table_name}_rejected.parquet"
    )

    rejected_data.to_parquet(
        output_path,
        index=False
    )

    print(
        f"{table_name}: {len(rejected_data)} rejected records"
    )


# =========================================
# 13. GENERATE CLEANING SUMMARY
# =========================================

summary = {}

for table_name, dataframe in silver_data.items():

    quarantined_rows = sum(
        len(group)
        for group in quarantine[table_name]
    )

    source_rows = source_counts[table_name]
    silver_rows = len(dataframe)
    duplicates = duplicate_counts[table_name]

    accounted_rows = (
        silver_rows
        + quarantined_rows
        + duplicates
    )

    summary[table_name] = {
        "source_rows": source_rows,
        "silver_rows": silver_rows,
        "quarantined_rows": quarantined_rows,
        "removed_duplicates": duplicates,
        "accounted_rows": accounted_rows,
        "difference": source_rows - accounted_rows,
        "status": (
            "PASS"
            if source_rows == accounted_rows
            else "FAIL"
        )
    }


# =========================================
# 14. SAVE SUMMARY JSON
# =========================================

summary_data = {
    "batch_id": BATCH_ID,
    "processed_at": datetime.now(timezone.utc).isoformat(),
    "tables": summary
}

with open(
    SILVER_DIR / "cleaning_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        summary_data,
        file,
        indent=4
    )


# =========================================
# 15. FINAL REPORT
# =========================================

print("\n========== DATA CLEANING SUMMARY ==========")

for table_name, result in summary.items():

    print(f"\n{table_name.upper()}")

    for key, value in result.items():
        print(f"{key}: {value}")

print("\n========== PIPELINE COMPLETED ==========")

if all(
    result["status"] == "PASS"
    for result in summary.values()
):
    print("ALL DATA QUALITY CHECKS PASSED!")

else:
    print("WARNING: SOME ROW COUNTS DO NOT RECONCILE.")

print("\nSilver location:", SILVER_DIR)
print("Quarantine location:", QUARANTINE_DIR)
