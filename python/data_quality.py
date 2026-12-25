
import json
import pandas as pd
from pathlib import Path


# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_DIR = BASE_DIR / "data" / "source"
BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"
QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"


# =========================================
# 2. LOAD MANIFEST
# =========================================

MANIFEST_FILE = SOURCE_DIR / "_manifest.json"

with open(MANIFEST_FILE, "r", encoding="utf-8") as file:
    manifest = json.load(file)

expected_counts = manifest["row_counts"]


# =========================================
# 3. FIND LATEST BRONZE BATCH
# =========================================

batches = sorted(
    [p for p in BRONZE_DIR.glob("batch_*") if p.is_dir()],
    key=lambda p: p.name
)

if not batches:
    raise FileNotFoundError("No Bronze batch found.")

BATCH_DIR = batches[-1]

with open(
    BATCH_DIR / "_batch_metadata.json",
    "r",
    encoding="utf-8"
) as file:
    batch_metadata = json.load(file)


# =========================================
# 4. DATASET CONFIGURATION
# =========================================

datasets = [
    "customers",
    "products",
    "stores",
    "orders",
    "sales_details"
]

results = {}
overall_status = True


# =========================================
# 5. VALIDATE EACH DATASET
# =========================================

print("\n========== DATA QUALITY VALIDATION ==========")

for table in datasets:

    print(f"\nChecking {table}...")

    # Manifest count
    manifest_rows = expected_counts[table]

    # Bronze source count
    bronze_file = BATCH_DIR / f"{table}.csv"
    bronze_rows = len(pd.read_csv(bronze_file))

    # Silver count
    silver_file = SILVER_DIR / f"{table}.parquet"
    silver_rows = len(pd.read_parquet(silver_file))

    # Quarantine count
    quarantine_file = (
        QUARANTINE_DIR / f"{table}_rejected.parquet"
    )

    quarantine_rows = len(
        pd.read_parquet(quarantine_file)
    )

    # Duplicate count from cleaning summary
    summary_file = SILVER_DIR / "cleaning_summary.json"

    with open(summary_file, "r", encoding="utf-8") as file:
        cleaning_summary = json.load(file)

    duplicate_rows = cleaning_summary["tables"][table][
        "removed_duplicates"
    ]

    # Reconciliation
    accounted_rows = (
        silver_rows
        + quarantine_rows
        + duplicate_rows
    )

    difference = manifest_rows - accounted_rows

    # Manifest vs Bronze
    bronze_match = manifest_rows == bronze_rows

    # Final status
    status = (
        manifest_rows == accounted_rows
        and bronze_match
        and manifest_rows == cleaning_summary["tables"][table]["source_rows"]
    )

    if not status:
        overall_status = False

    results[table] = {
        "manifest_rows": manifest_rows,
        "bronze_rows": bronze_rows,
        "silver_rows": silver_rows,
        "quarantined_rows": quarantine_rows,
        "removed_duplicates": duplicate_rows,
        "accounted_rows": accounted_rows,
        "difference": difference,
        "status": "PASS" if status else "FAIL"
    }

    print("Manifest rows:", manifest_rows)
    print("Bronze rows:", bronze_rows)
    print("Silver rows:", silver_rows)
    print("Quarantined rows:", quarantine_rows)
    print("Removed duplicates:", duplicate_rows)
    print("Accounted rows:", accounted_rows)
    print("Difference:", difference)
    print("Status:", "PASS" if status else "FAIL")


# =========================================
# 6. SAVE DATA QUALITY REPORT
# =========================================

report = {
    "seed": manifest["seed"],
    "batch_id": batch_metadata["batch_id"],
    "validation_results": results,
    "overall_status": "PASS" if overall_status else "FAIL"
}

report_file = SILVER_DIR / "data_quality_report.json"

with open(report_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)


# =========================================
# 7. FINAL SUMMARY
# =========================================

print("\n========== FINAL DATA QUALITY REPORT ==========")

for table, result in results.items():

    print(
        f"{table}: {result['status']}"
    )

print("\nOverall Status:",
      "PASS" if overall_status else "FAIL")

print("\nReport saved at:", report_file)

if overall_status:
    print("\nALL DATA QUALITY CHECKS PASSED!")

else:
    print("\nDATA QUALITY ISSUES DETECTED!")
