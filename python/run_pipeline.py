
import argparse
import os
import subprocess
import sys
import getpass
import json
import psycopg2
from datetime import datetime


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

DB_CONFIG = {
    "host": "localhost",
    "database": "retail_db",
    "user": "postgres",
    "password": os.environ.get("PGPASSWORD") or getpass.getpass(
        "Enter PostgreSQL password: "
    )
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def create_audit_run(pipeline_name, batch_date):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO audit.pipeline_runs (
                    pipeline_name,
                    batch_date,
                    status
                )
                VALUES (%s, %s, %s)
                RETURNING run_id;
            """, (pipeline_name, batch_date, "RUNNING"))

            run_id = cur.fetchone()[0]

        conn.commit()
        return run_id

    finally:
        conn.close()


def update_audit_run(
    run_id,
    status,
    records_processed=0,
    records_inserted=0,
    records_updated=0,
    error_message=None
):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE audit.pipeline_runs
                SET
                    end_time = CURRENT_TIMESTAMP,
                    status = %s,
                    records_processed = %s,
                    records_inserted = %s,
                    records_updated = %s,
                    error_message = %s
                WHERE run_id = %s;
            """, (
                status,
                records_processed,
                records_inserted,
                records_updated,
                error_message,
                run_id
            ))

        conn.commit()

    finally:
        conn.close()


def run_script(script_name, arguments=None):
    script_path = os.path.join(SCRIPT_DIR, script_name)

    if not os.path.exists(script_path):
        raise FileNotFoundError(
            f"Script not found: {script_path}"
        )

    command = [sys.executable, script_path]

    if arguments:
        command.extend(arguments)

    print("\n" + "=" * 60)
    print(f"RUNNING: {script_name}")
    print("=" * 60)

    env = os.environ.copy()
    env["PGPASSWORD"] = DB_CONFIG["password"]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        env=env,
        cwd=PROJECT_DIR
    )

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError(
            f"{script_name} failed with exit code {result.returncode}"
        )

    counts = {
        "records_processed": 0,
        "records_inserted": 0,
        "records_updated": 0
    }

    for line in result.stdout.splitlines():
        if line.startswith("AUDIT_COUNTS:"):
            json_data = line.replace("AUDIT_COUNTS:", "", 1)
            counts = json.loads(json_data)
            break

    return counts


# FULL PIPELINE

def run_full_pipeline():

    run_script("bronze_ingestion.py")

    run_script("bronze_to_silver.py")

    run_script("data_quality.py")

    run_script("silver_to_gold.py")


# INCREMENTAL PIPELINE

def run_incremental_pipeline(batch_date):

    batch_id = batch_date.replace("-", "")

    batch_file = os.path.join(
        PROJECT_DIR,
        "data",
        "incremental",
        f"batch_{batch_id}",
        "customer_updates.csv"
    )

    if os.path.exists(batch_file):

        print("\nExisting incremental batch found.")
        print(f"Using existing batch: {batch_file}")
        print("Skipping generation to preserve the original batch data.")

    else:

        print("\nNo existing incremental batch found.")
        print("Generating a new incremental batch.")

        run_script(
            "generate_incremental.py",
            ["--date", batch_date]
        )

    counts = run_script(
        "apply_customer_scd2.py",
        ["--date", batch_date]
    )

    return counts


# MAIN FUNCTION

def main():

    parser = argparse.ArgumentParser(
        description="BrightCart Retail Data Engineering Pipeline"
    )

    parser.add_argument(
        "--incremental",
        action="store_true",
        help="Run incremental customer update pipeline"
    )

    parser.add_argument(
        "--date",
        type=str,
        help="Batch date in YYYY-MM-DD format"
    )

    args = parser.parse_args()

    batch_date = None

    if args.incremental:

        if not args.date:
            parser.error("--date is required with --incremental")

        try:
            datetime.strptime(args.date, "%Y-%m-%d")

        except ValueError:
            parser.error("Date must be in YYYY-MM-DD format")

        batch_date = args.date

    pipeline_name = (
        "BrightCart_Retail_Pipeline_INCREMENTAL"
        if args.incremental
        else "BrightCart_Retail_Pipeline_FULL"
    )

    print("\n" + "=" * 60)
    print("BRIGHTCART RETAIL DATA ENGINEERING PIPELINE")
    print("=" * 60)

    run_id = create_audit_run(
        pipeline_name,
        batch_date
    )

    print(f"\nAudit Run ID: {run_id}")

    records_processed = 0
    records_inserted = 0
    records_updated = 0

    try:

        if args.incremental:

            counts = run_incremental_pipeline(batch_date)

            records_processed = counts.get(
                "records_processed", 0
            )

            records_inserted = counts.get(
                "records_inserted", 0
            )

            records_updated = counts.get(
                "records_updated", 0
            )

        else:

            run_full_pipeline()

        update_audit_run(
            run_id,
            "SUCCESS",
            records_processed,
            records_inserted,
            records_updated
        )

        print("\n" + "=" * 60)
        print("PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print(f"Audit Run ID: {run_id}")
        print(f"Records Processed: {records_processed}")
        print(f"Records Inserted: {records_inserted}")
        print(f"Records Updated: {records_updated}")

    except Exception as error:

        update_audit_run(
            run_id,
            "FAILED",
            records_processed,
            records_inserted,
            records_updated,
            str(error)
        )

        print("\n" + "=" * 60)
        print("PIPELINE FAILED")
        print("=" * 60)

        print(f"Audit Run ID: {run_id}")
        print(f"Error: {error}")

        sys.exit(1)


if __name__ == "__main__":
    main()