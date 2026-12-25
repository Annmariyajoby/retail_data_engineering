
import os
import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SILVER_DIR = os.path.join(PROJECT_DIR, "data", "silver")

FILES = [
    "customers.parquet",
    "products.parquet",
    "stores.parquet",
    "orders.parquet",
    "sales_details.parquet"
]


def inspect_file(filename):
    path = os.path.join(SILVER_DIR, filename)

    print("\n" + "=" * 60)
    print(f"FILE: {filename}")
    print("=" * 60)

    if not os.path.exists(path):
        print("ERROR: File not found!")
        return

    df = pd.read_parquet(path)

    print("\nTotal Rows:", len(df))
    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nFirst 5 Records:")
    print(df.head().to_string(index=False))

    if filename == "sales_details.parquet":
        print("\n" + "-" * 60)
        print("SALES REVENUE VALIDATION")
        print("-" * 60)

        df["expected_gross_revenue"] = (
            df["quantity"] * df["unit_price"]
        )

        df["expected_discount_amount"] = (
            df["expected_gross_revenue"]
            * df["discount_pct"] / 100
        )

        df["expected_net_revenue"] = (
            df["expected_gross_revenue"]
            - df["expected_discount_amount"]
        )

        df["revenue_difference"] = (
            df["revenue"] - df["expected_net_revenue"]
        )

        print("\nDiscount Percentage Range:")
        print("Minimum:", df["discount_pct"].min())
        print("Maximum:", df["discount_pct"].max())

        print("\nRevenue Validation:")
        print(
            "Matching Records:",
            (df["revenue_difference"].abs() < 0.01).sum()
        )

        print(
            "Mismatched Records:",
            (df["revenue_difference"].abs() >= 0.01).sum()
        )

        print("\nRevenue Totals:")
        print("Gross Revenue:", round(df["expected_gross_revenue"].sum(), 2))
        print("Discount Amount:", round(df["expected_discount_amount"].sum(), 2))
        print("Net Revenue:", round(df["revenue"].sum(), 2))

        print("\nRevenue Validation Sample:")
        print(
            df[
                [
                    "quantity",
                    "unit_price",
                    "discount_pct",
                    "expected_gross_revenue",
                    "expected_discount_amount",
                    "revenue",
                    "revenue_difference"
                ]
            ].head(10).to_string(index=False)
        )


def main():
    print("\n" + "=" * 60)
    print("BRIGHTCART SILVER DATA INSPECTION")
    print("=" * 60)

    for filename in FILES:
        inspect_file(filename)

    print("\n" + "=" * 60)
    print("SILVER DATA INSPECTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()