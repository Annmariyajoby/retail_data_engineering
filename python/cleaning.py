# =========================================
# RETAIL DATA PLATFORM
# DATA CLEANING AND TRANSFORMATION
# =========================================

import os
import pandas as pd
import numpy as np
import json

# =========================================
# 1. DEFINE PROJECT PATHS
# =========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCE_DIR = os.path.join(BASE_DIR, "data", "source")
SILVER_DIR = os.path.join(BASE_DIR, "data", "silver")
QUARANTINE_DIR = os.path.join(BASE_DIR, "data", "quarantine")

os.makedirs(SILVER_DIR, exist_ok=True)
os.makedirs(QUARANTINE_DIR, exist_ok=True)

# =========================================
# 2. LOAD SOURCE DATA
# =========================================

print("DATA CLEANING STARTED")

customers = pd.read_csv(os.path.join(SOURCE_DIR, "customers.csv"), dtype=str)
products = pd.read_csv(os.path.join(SOURCE_DIR, "products.csv"), dtype=str)
stores = pd.read_csv(os.path.join(SOURCE_DIR, "stores.csv"), dtype=str)
orders = pd.read_csv(os.path.join(SOURCE_DIR, "orders.csv"), dtype=str)
sales = pd.read_csv(os.path.join(SOURCE_DIR, "sales_details.csv"), dtype=str)

print("Source files loaded successfully")

# =========================================
# 3. QUARANTINE STORAGE
# =========================================

quarantine = {
    "customers": [],
    "products": [],
    "stores": [],
    "orders": [],
    "sales_details": []
}


def add_to_quarantine(data, table_name, mask, reason):
    rejected = data.loc[mask].copy()

    if not rejected.empty:
        rejected["reject_reason"] = reason
        quarantine[table_name].append(rejected)


# =========================================
# 4. CLEAN CUSTOMERS
# =========================================

print("Cleaning customers...")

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
    | customers["email"].eq("")
    | customers["registration_date"].isna()
)

add_to_quarantine(
    customers,
    "customers",
    invalid_customers,
    "Missing customer ID, email or invalid registration date"
)

customers = customers.loc[~invalid_customers].copy()

duplicate_customers = customers.duplicated(
    subset=["email"],
    keep="first"
)

add_to_quarantine(
    customers,
    "customers",
    duplicate_customers,
    "Duplicate customer email"
)

customers = customers.loc[~duplicate_customers].copy()

customers["segment"] = customers["segment"].str.strip().str.title()

customers.to_parquet(
    os.path.join(SILVER_DIR, "customers.parquet"),
    index=False
)


# =========================================
# 5. CLEAN PRODUCTS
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
    | products["product_name"].isna()
    | products["unit_price"].isna()
    | products["unit_cost"].isna()
    | (products["unit_price"] <= 0)
    | (products["unit_cost"] <= 0)
)

add_to_quarantine(
    products,
    "products",
    invalid_products,
    "Missing or invalid product information or price"
)

products = products.loc[~invalid_products].copy()

duplicate_products = products.duplicated(
    subset=["product_id"],
    keep="first"
)

add_to_quarantine(
    products,
    "products",
    duplicate_products,
    "Duplicate product ID"
)

products = products.loc[~duplicate_products].copy()

products.to_parquet(
    os.path.join(SILVER_DIR, "products.parquet"),
    index=False
)


# =========================================
# 6. CLEAN STORES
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
    | stores["store_name"].isna()
    | stores["opened_date"].isna()
)

add_to_quarantine(
    stores,
    "stores",
    invalid_stores,
    "Missing or invalid store information"
)

stores = stores.loc[~invalid_stores].copy()

duplicate_stores = stores.duplicated(
    subset=["store_id"],
    keep="first"
)

add_to_quarantine(
    stores,
    "stores",
    duplicate_stores,
    "Duplicate store ID"
)

stores = stores.loc[~duplicate_stores].copy()

stores.to_parquet(
    os.path.join(SILVER_DIR, "stores.parquet"),
    index=False
)


# =========================================
# 7. CLEAN ORDERS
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
    | orders["customer_id"].isna()
    | orders["store_id"].isna()
    | orders["order_date"].isna()
    | ~orders["customer_id"].isin(valid_customer_ids)
    | ~orders["store_id"].isin(valid_store_ids)
)

add_to_quarantine(
    orders,
    "orders",
    invalid_orders,
    "Missing customer/store ID, invalid reference or invalid order date"
)

orders = orders.loc[~invalid_orders].copy()

duplicate_orders = orders.duplicated(
    subset=["order_id"],
    keep="first"
)

add_to_quarantine(
    orders,
    "orders",
    duplicate_orders,
    "Duplicate order ID"
)

orders = orders.loc[~duplicate_orders].copy()

# Check whether orders occurred before customer registration

customer_dates = customers[
    ["customer_id", "registration_date"]
]

orders = orders.merge(
    customer_dates,
    on="customer_id",
    how="left"
)

orders["registration_date"] = pd.to_datetime(
    orders["registration_date"],
    errors="coerce"
)

orders_before_registration = (
    orders["order_date"] < orders["registration_date"]
)

add_to_quarantine(
    orders,
    "orders",
    orders_before_registration,
    "Order date is before customer registration date"
)

orders = orders.loc[~orders_before_registration].copy()

orders = orders.drop(columns=["registration_date"])

orders.to_parquet(
    os.path.join(SILVER_DIR, "orders.parquet"),
    index=False
)


# =========================================
# 8. CLEAN SALES DETAILS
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
    | sales["order_id"].isna()
    | sales["product_id"].isna()
    | sales["quantity"].isna()
    | sales["unit_price"].isna()
    | sales["discount_pct"].isna()
    | (sales["quantity"] <= 0)
    | (sales["unit_price"] <= 0)
    | (~sales["discount_pct"].isin([0, 5, 10, 15, 20]))
    | (~sales["order_id"].isin(valid_order_ids))
    | (~sales["product_id"].isin(valid_product_ids))
)

add_to_quarantine(
    sales,
    "sales_details",
    invalid_sales,
    "Missing or invalid sales data, quantity, price, discount or reference"
)

sales = sales.loc[~invalid_sales].copy()

# Check sales prices against product prices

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

add_to_quarantine(
    sales,
    "sales_details",
    wrong_prices,
    "Sales unit price does not match product price"
)

sales = sales.loc[~wrong_prices].copy()

sales = sales.drop(columns=["expected_unit_price"])

# Remove duplicate transactions

duplicate_sales = sales.duplicated(
    subset=[
        "order_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct"
    ],
    keep="first"
)

add_to_quarantine(
    sales,
    "sales_details",
    duplicate_sales,
    "Duplicate sales transaction"
)

sales = sales.loc[~duplicate_sales].copy()

sales["revenue"] = (
    sales["quantity"]
    * sales["unit_price"]
    * (1 - sales["discount_pct"] / 100)
).round(2)

sales.to_parquet(
    os.path.join(SILVER_DIR, "sales_details.parquet"),
    index=False
)


# =========================================
# 9. SAVE QUARANTINED RECORDS
# =========================================

print("Saving quarantined records...")

for table_name, rejected_groups in quarantine.items():

    if rejected_groups:
        rejected_data = pd.concat(
            rejected_groups,
            ignore_index=True
        )

        rejected_data.to_parquet(
            os.path.join(
                QUARANTINE_DIR,
                f"{table_name}_rejected.parquet"
            ),
            index=False
        )


# =========================================
# 10. GENERATE CLEANING SUMMARY
# =========================================

summary = {
    "customers": {
        "source_rows": len(pd.read_csv(
            os.path.join(SOURCE_DIR, "customers.csv")
        )),
        "silver_rows": len(customers)
    },

    "products": {
        "source_rows": len(pd.read_csv(
            os.path.join(SOURCE_DIR, "products.csv")
        )),
        "silver_rows": len(products)
    },

    "stores": {
        "source_rows": len(pd.read_csv(
            os.path.join(SOURCE_DIR, "stores.csv")
        )),
        "silver_rows": len(stores)
    },

    "orders": {
        "source_rows": len(pd.read_csv(
            os.path.join(SOURCE_DIR, "orders.csv")
        )),
        "silver_rows": len(orders)
    },

    "sales_details": {
        "source_rows": len(pd.read_csv(
            os.path.join(SOURCE_DIR, "sales_details.csv")
        )),
        "silver_rows": len(sales)
    },

    "quarantined_rows": {
        table: sum(len(group) for group in groups)
        for table, groups in quarantine.items()
    }
}

with open(
    os.path.join(SILVER_DIR, "cleaning_summary.json"),
    "w"
) as file:
    json.dump(summary, file, indent=4, default=str)


# =========================================
# 11. DISPLAY FINAL SUMMARY
# =========================================

print("\n========== DATA CLEANING SUMMARY ==========")

print("Customers:", len(customers))
print("Products:", len(products))
print("Stores:", len(stores))
print("Orders:", len(orders))
print("Sales Details:", len(sales))

print("\nQuarantined Records:")

for table_name, rejected_groups in quarantine.items():
    total = sum(len(group) for group in rejected_groups)
    print(f"{table_name}: {total}")

print("\nCleaned Parquet files saved in:", SILVER_DIR)
print("Quarantined files saved in:", QUARANTINE_DIR)

print("\nDATA CLEANING COMPLETED!")