import pandas as pd
import numpy as np
from faker import Faker
import argparse
import os
import json

# ==========================================
# COMMAND-LINE ARGUMENTS
# ==========================================

parser = argparse.ArgumentParser(
    description="Retail Data Engineering Dataset Generator"
)

parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--lines", type=int, default=1000000)
parser.add_argument("--out", type=str, default="data/source/")

args = parser.parse_args()

if not 400000 <= args.lines <= 2400000:
    raise ValueError("Sales lines must be between 400000 and 2400000.")

np.random.seed(args.seed)

fake = Faker("en_IN")
Faker.seed(args.seed)

os.makedirs(args.out, exist_ok=True)

print("Retail Dataset Generation Started")
print("Seed:", args.seed)
print("Sales Lines:", args.lines)


# ==========================================
# CUSTOMER DATA GENERATION
# ==========================================

print("\nGenerating customers...")

NUM_CUSTOMERS = 50000

customers = pd.DataFrame({
    "customer_id": np.arange(1, NUM_CUSTOMERS + 1),

    "first_name": [
        fake.first_name() for _ in range(NUM_CUSTOMERS)
    ],

    "last_name": [
        fake.last_name() for _ in range(NUM_CUSTOMERS)
    ],

    "email": [
        fake.unique.email() for _ in range(NUM_CUSTOMERS)
    ],

    "phone": [
        fake.phone_number() for _ in range(NUM_CUSTOMERS)
    ],

    "city": np.random.choice(
        ["Mumbai", "Delhi", "Kochi", "Chennai", "Bangalore"],
        NUM_CUSTOMERS
    ),

    "region": np.random.choice(
        ["North", "South", "East", "West"],
        NUM_CUSTOMERS
    ),

    "segment": np.random.choice(
        ["Regular", "Premium"],
        NUM_CUSTOMERS,
        p=[0.75, 0.25]
    ),

    # Corrected registration dates
    "registration_date": [
        fake.date_between(
            start_date=pd.Timestamp("2020-01-01").date(),
            end_date=pd.Timestamp("2022-12-31").date()
        )
        for _ in range(NUM_CUSTOMERS)
    ]
})

print("Customers generated:", len(customers))


# ==========================================
# PRODUCT DATA GENERATION
# ==========================================

print("\nGenerating products...")

NUM_PRODUCTS = 1000

categories = [
    "Electronics",
    "Clothing",
    "Furniture",
    "Groceries",
    "Accessories"
]

products = pd.DataFrame({
    "product_id": np.arange(1, NUM_PRODUCTS + 1),

    "product_name": [
        fake.word().capitalize() + " " +
        fake.word().capitalize()
        for _ in range(NUM_PRODUCTS)
    ],

    "category": np.random.choice(categories, NUM_PRODUCTS),

    "sub_category": np.random.choice(
        ["Premium", "Standard", "Basic"],
        NUM_PRODUCTS
    ),

    "brand": [
        fake.company() for _ in range(NUM_PRODUCTS)
    ]
})

products["unit_price"] = np.random.uniform(
    100, 50000, NUM_PRODUCTS
).round(2)

margin_ranges = {
    "Electronics": (0.15, 0.35),
    "Clothing": (0.30, 0.60),
    "Furniture": (0.20, 0.45),
    "Groceries": (0.15, 0.30),
    "Accessories": (0.35, 0.60)
}

products["margin"] = [
    np.random.uniform(
        margin_ranges[category][0],
        margin_ranges[category][1]
    )
    for category in products["category"]
]

products["unit_cost"] = (
    products["unit_price"] * (1 - products["margin"])
).round(2)

products.drop(columns=["margin"], inplace=True)

print("Products generated:", len(products))


# ==========================================
# STORE DATA GENERATION
# ==========================================

print("\nGenerating stores...")

store_types = (
    ["Flagship"] * 5 +
    ["Standard"] * 12 +
    ["Express"] * 8
)

stores = pd.DataFrame({
    "store_id": np.arange(1, 26),

    "store_name": [
        f"Retail Store {i}" for i in range(1, 26)
    ],

    "city": np.random.choice(
        ["Mumbai", "Delhi", "Kochi", "Chennai", "Bangalore"],
        25
    ),

    "region": np.random.choice(
        ["North", "South", "East", "West"],
        25
    ),

    "store_type": store_types,

    "opened_date": [
        fake.date_between(
            start_date="-10y",
            end_date="-1y"
        )
        for _ in range(25)
    ]
})

print("Stores generated:", len(stores))


# ==========================================
# ORDER DATA GENERATION
# ==========================================

print("\nGenerating orders...")

NUM_ORDERS = 400000

order_ids = np.arange(1, NUM_ORDERS + 1)

# Customer selection with loyalty pattern

customer_weights = np.arange(
    1, NUM_CUSTOMERS + 1, dtype=float
)

customer_weights = 1 / (customer_weights ** 0.7)
customer_weights /= customer_weights.sum()

customer_ids = np.random.choice(
    customers["customer_id"],
    size=NUM_ORDERS,
    p=customer_weights
)

# Store selection

store_weights = np.where(
    stores["store_type"] == "Flagship",
    3.0,
    np.where(
        stores["store_type"] == "Standard",
        2.0,
        1.0
    )
).astype(float)

store_weights *= np.where(
    stores["region"] == "East",
    0.55,
    1.0
)

store_weights /= store_weights.sum()

selected_stores = np.random.choice(
    stores["store_id"],
    size=NUM_ORDERS,
    p=store_weights
)

# Order dates

dates = pd.date_range(
    start="2023-01-01",
    end="2025-12-31",
    freq="D"
)

weights = np.ones(len(dates))

for i, date in enumerate(dates):

    if date.month in [11, 12]:
        weights[i] *= 2.5

    if date.weekday() >= 5:
        weights[i] *= 1.5

    if date.year == 2024:
        weights[i] *= 1.1

    elif date.year == 2025:
        weights[i] *= 1.2

weights /= weights.sum()

order_dates = np.random.choice(
    dates,
    size=NUM_ORDERS,
    p=weights
)

order_dates = pd.to_datetime(order_dates)

# Ensure registration date is before order date

registration_lookup = customers.set_index(
    "customer_id"
)["registration_date"]

selected_registration_dates = pd.to_datetime(
    registration_lookup.loc[customer_ids].values
)

order_dates = pd.to_datetime(
    np.maximum(
        order_dates.values,
        selected_registration_dates.values
    )
)

orders = pd.DataFrame({
    "order_id": order_ids,
    "customer_id": customer_ids,
    "store_id": selected_stores,
    "order_date": order_dates.strftime("%Y-%m-%d"),

    "channel": np.random.choice(
        ["In-store", "Online"],
        NUM_ORDERS,
        p=[0.6, 0.4]
    ),

    "payment_method": np.random.choice(
        ["UPI", "Cash", "Card", "Net Banking"],
        NUM_ORDERS
    )
})

print("Orders generated:", len(orders))


# ==========================================
# SALES DETAILS GENERATION
# ==========================================

print("\nGenerating sales details...")

NUM_LINES = args.lines

# Assign 1 to 6 lines per order

line_counts = np.ones(NUM_ORDERS, dtype=int)

remaining = NUM_LINES - NUM_ORDERS

while remaining > 0:

    eligible = np.where(line_counts < 6)[0]

    selected = np.random.choice(
        eligible,
        size=min(remaining, len(eligible)),
        replace=False
    )

    line_counts[selected] += 1

    remaining -= len(selected)

sales_order_ids = np.repeat(
    orders["order_id"].values,
    line_counts
)

# Weighted product selection

product_weights = (
    np.arange(1, NUM_PRODUCTS + 1, dtype=float)[::-1] ** 1.5
)

product_weights /= product_weights.sum()

selected_products = np.random.choice(
    products["product_id"],
    size=NUM_LINES,
    p=product_weights
)

# Product prices

price_lookup = products.set_index(
    "product_id"
)["unit_price"]

sales_prices = price_lookup.loc[selected_products].values

# Quantities

quantities = np.random.randint(
    1, 6, size=NUM_LINES
)

# Discounts

sales_months = pd.to_datetime(
    orders.set_index("order_id").loc[
        sales_order_ids, "order_date"
    ].values
).month

discounts = np.random.choice(
    [0, 5, 10, 15, 20],
    size=NUM_LINES,
    p=[0.70, 0.12, 0.08, 0.06, 0.04]
)

# Higher discounts during November

november_mask = sales_months == 11

discounts[november_mask] = np.random.choice(
    [0, 5, 10, 15, 20],
    size=november_mask.sum(),
    p=[0.50, 0.15, 0.15, 0.12, 0.08]
)

sales_details = pd.DataFrame({
    "line_id": np.arange(1, NUM_LINES + 1),
    "order_id": sales_order_ids,
    "product_id": selected_products,
    "quantity": quantities,
    "unit_price": sales_prices,
    "discount_pct": discounts
})

print("Sales details generated:", len(sales_details))


# ==========================================
# DATA QUALITY ISSUE INJECTION
# ==========================================

print("\nInjecting data quality issues...")

# 1. Duplicate customers

duplicate_customer_count = 500

duplicate_customers = customers.sample(
    n=duplicate_customer_count,
    random_state=args.seed
).copy()

duplicate_customers["customer_id"] = np.arange(
    50001, 50501
)

duplicate_customers["email"] = (
    duplicate_customers["email"].str.upper()
)

customers = pd.concat(
    [customers, duplicate_customers],
    ignore_index=True
)

# 2. Messy city names

messy_city_count = 1000

messy_indices = np.random.choice(
    np.arange(NUM_CUSTOMERS),
    messy_city_count,
    replace=False
)

customers.loc[messy_indices, "city"] = (
    customers.loc[messy_indices, "city"].str.upper()
)

# 3. Missing customer IDs

missing_customer_count = 2000

missing_customer_indices = np.random.choice(
    orders.index,
    missing_customer_count,
    replace=False
)

orders["customer_id"] = orders["customer_id"].astype("string")

orders.loc[
    missing_customer_indices, "customer_id"
] = ""

# 4. Bad dates

bad_date_count = 1200

bad_date_indices = np.random.choice(
    orders.index,
    bad_date_count,
    replace=False
)

for i, idx in enumerate(bad_date_indices):

    if i % 2 == 0:
        orders.loc[idx, "order_date"] = "2024-02-30"

    else:
        orders.loc[idx, "order_date"] = "07/03/2024"

# 5. Invalid store references

invalid_store_count = 1200

invalid_store_indices = np.random.choice(
    orders.index,
    invalid_store_count,
    replace=False
)

orders["store_id"] = orders["store_id"].astype("string")

orders.loc[
    invalid_store_indices, "store_id"
] = "9999"

# 6. Invalid quantities

invalid_quantity_count = 2000

invalid_quantity_indices = np.random.choice(
    sales_details.index,
    invalid_quantity_count,
    replace=False
)

sales_details.loc[
    invalid_quantity_indices, "quantity"
] = 0

# 7. Invalid product prices

invalid_price_count = 5

invalid_price_indices = np.random.choice(
    products.index,
    invalid_price_count,
    replace=False
)

for i, idx in enumerate(invalid_price_indices):

    if i % 2 == 0:
        products.loc[idx, "unit_price"] = np.nan

    else:
        products.loc[idx, "unit_price"] = (
            products.loc[idx, "unit_cost"] - 10
        )

# 8. Duplicate transactions

duplicate_transaction_count = 5000

duplicate_transactions = sales_details.sample(
    n=duplicate_transaction_count,
    random_state=args.seed
).copy()

duplicate_transactions["line_id"] = np.arange(
    len(sales_details) + 1,
    len(sales_details) + duplicate_transaction_count + 1
)

sales_details = pd.concat(
    [sales_details, duplicate_transactions],
    ignore_index=True
)

print("Data quality issues injected successfully!")


# ==========================================
# SAVE FINAL CSV FILES
# ==========================================

print("\nSaving CSV files...")

customers.to_csv(
    os.path.join(args.out, "customers.csv"),
    index=False
)

products.to_csv(
    os.path.join(args.out, "products.csv"),
    index=False
)

stores.to_csv(
    os.path.join(args.out, "stores.csv"),
    index=False
)

orders.to_csv(
    os.path.join(args.out, "orders.csv"),
    index=False
)

sales_details.to_csv(
    os.path.join(args.out, "sales_details.csv"),
    index=False
)

# ==========================================
# CREATE MANIFEST JSON
# ==========================================

manifest = {
    "seed": args.seed,

    "row_counts": {
        "customers": len(customers),
        "products": len(products),
        "stores": len(stores),
        "orders": len(orders),
        "sales_details": len(sales_details)
    },

    "data_quality_issues": {
        "duplicate_customers": duplicate_customer_count,
        "messy_cities": messy_city_count,
        "missing_customer_id": missing_customer_count,
        "bad_dates": bad_date_count,
        "invalid_store_references": invalid_store_count,
        "invalid_quantities": invalid_quantity_count,
        "invalid_product_prices": invalid_price_count,
        "duplicate_transactions": duplicate_transaction_count
    }
}

with open(
    os.path.join(args.out, "_manifest.json"),
    "w"
) as file:

    json.dump(manifest, file, indent=4)

# ==========================================
# GENERATION SUMMARY
# ==========================================

print("\n========== GENERATION SUMMARY ==========")

print(json.dumps(manifest, indent=4))

print("\nAll CSV files saved successfully!")

print("\nDATA GENERATION COMPLETED!")