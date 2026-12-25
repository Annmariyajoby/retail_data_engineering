
import shutil
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_DIR = BASE_DIR / "data" / "source"
BRONZE_DIR = BASE_DIR / "data" / "bronze"


def generate_batch_id():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"batch_{timestamp}"


def calculate_checksum(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def bronze_ingestion():

    print("\n===== BRONZE INGESTION STARTED =====")

    if not SOURCE_DIR.exists():
        raise FileNotFoundError("Source directory does not exist.")

    csv_files = sorted(SOURCE_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError("No CSV files found in source directory.")

    batch_id = generate_batch_id()

    batch_dir = BRONZE_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=False)

    ingested_at = datetime.now(timezone.utc).isoformat()

    metadata = {
        "batch_id": batch_id,
        "ingested_at": ingested_at,
        "files": []
    }

    for source_file in csv_files:

        destination_file = batch_dir / source_file.name

        # Copy original file without modifying its contents
        shutil.copy2(source_file, destination_file)

        file_metadata = {
            "source_file": source_file.name,
            "batch_id": batch_id,
            "ingested_at": ingested_at,
            "source_rows": sum(1 for _ in open(source_file, encoding="utf-8-sig")) - 1,
            "file_size_bytes": source_file.stat().st_size,
            "sha256": calculate_checksum(source_file)
        }

        metadata["files"].append(file_metadata)

        print(f"Copied: {source_file.name}")

    # Save ingestion metadata
    metadata_file = batch_dir / "_batch_metadata.json"

    with open(metadata_file, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    # Copy source manifest unchanged if available
    manifest = SOURCE_DIR / "_manifest.json"

    if manifest.exists():
        shutil.copy2(manifest, batch_dir / "_manifest.json")

    print("\n===== BRONZE INGESTION COMPLETED =====")
    print(f"Batch ID: {batch_id}")
    print(f"Files ingested: {len(csv_files)}")
    print(f"Bronze location: {batch_dir}")


if __name__ == "__main__":
    bronze_ingestion()
