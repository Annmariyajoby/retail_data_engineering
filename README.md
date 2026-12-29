# 🛒 BrightCart – Retail Data Engineering Platform

An end-to-end Retail Data Engineering Platform developed using Python, Pandas, PostgreSQL, SQL and Power BI.

BrightCart demonstrates how raw retail data can be generated, ingested, cleaned, transformed, modelled and analysed through a structured data engineering pipeline.

---

## 📌 1. Project Overview

BrightCart is a Retail Data Engineering Platform designed to process synthetic retail datasets and transform them into analytics-ready data.

The project implements a Medallion Architecture consisting of Bronze, Silver and Gold layers, along with incremental data processing, data quality validation, SCD Type 2 customer history tracking, pipeline auditing and interactive Power BI dashboards.

### Project Objectives

- Generate realistic synthetic retail datasets.
- Ingest CSV files into PostgreSQL.
- Implement Bronze, Silver and Gold data layers.
- Identify and handle duplicate, missing and invalid records.
- Perform data cleaning and transformation using Pandas.
- Build a dimensional star schema.
- Implement incremental data processing.
- Track customer history using SCD Type 2.
- Maintain pipeline execution records.
- Develop interactive Power BI dashboards.
- Perform SQL-based business analysis.

---

## 🛠️ 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Data generation and pipeline development |
| Pandas | Data cleaning and transformation |
| NumPy | Numerical operations |
| Faker | Synthetic retail data generation |
| PyArrow | Parquet file processing |
| PostgreSQL 16 | Database and Gold layer |
| SQL | Data modelling and analysis |
| psycopg2 | Python–PostgreSQL connectivity |
| python-dotenv | Database configuration |
| Power BI Desktop | Interactive dashboards |
| Visual Studio Code | Development environment |
| Git | Version control |
| GitHub | Project repository |

---

## 🏗️ 3. Project Architecture

The project follows the Medallion Architecture.

### Data Flow

```text
Synthetic Data Generation
          |
          v
     SOURCE CSV
          |
          v
     BRONZE LAYER
       (Raw Data)
          |
          v
     SILVER LAYER
   (Cleaned Data)
          |
          +------> QUARANTINE
          |        (Rejected Records)
          |
          v
      GOLD LAYER
    (PostgreSQL)
          |
          v
   POWER BI DASHBOARDS
```

### Bronze Layer – Raw Data

- Stores original source CSV files.
- Maintains batch-based ingestion.
- Preserves raw data without modification.
- Organises data into separate ingestion batches.
- Tracks batch information.

### Silver Layer – Cleaned Data

- Removes duplicate records.
- Handles missing and invalid values.
- Performs data validation.
- Converts cleaned datasets into Parquet format.
- Maintains cleaned datasets for further processing.

### Quarantine Layer – Rejected Data

- Stores records that fail validation.
- Separates invalid records from clean datasets.
- Supports data quality investigation.

### Gold Layer – Analytics

- Stores business-ready data in PostgreSQL.
- Implements a dimensional star schema.
- Uses surrogate keys.
- Implements SCD Type 2 for customer city changes.
- Supports incremental processing.
- Provides analytics-ready tables for Power BI.

---

## 📂 4. Project Structure

```text
retail_data_engineering/
│
├── data/
│   ├── source/
│   ├── bronze/
│   ├── silver/
│   ├── quarantine/
│   └── incremental/
│
├── python/
│   ├── generate_data.py
│   ├── ingestion.py
│   ├── bronze_ingestion.py
│   ├── bronze_to_silver.py
│   ├── cleaning.py
│   ├── inspect_silver.py
│   ├── data_quality.py
│   ├── generate_incremental.py
│   ├── apply_customer_scd2.py
│   ├── silver_to_gold.py
│   ├── run_pipeline.py
│   └── db.py
│
├── sql/
│   ├── database_creation.sql
│   ├── basic_queries.sql
│   ├── advanced_queries.sql
│   ├── dimensional_model.sql
│   ├── dim_date.sql
│   ├── gold_schema.sql
│   ├── load_dimensions.sql
│   └── load_fact_sales.sql
│
├── reports/
│   ├──retail__data_engineering.pbix
│   └── data_quality_report.md
│
├── powerbi/
│   └── brightcart_dashboard_new.pbix
|   └── retail__data_engineering.pbix
│
├── diagrams/
│   └── BrightCart_Star_Schema.pbix
│
├── docs/
│   ├── architecture.png
│   ├── data_model.png
│   ├── data_quality_report.md
│   └── project_documentation.md
│
├── logs/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

**Note:** Generated datasets, virtual environments and sensitive environment files are excluded from GitHub where appropriate. The Gold layer is stored in PostgreSQL.

---

## 📊 5. Dataset Description

The project generates five synthetic retail datasets.

| Dataset | Generated Records | Cleaned Records |
|---|---:|---:|
| Customers | 50,500 | 50,000 |
| Products | 1,000 | 997 |
| Stores | 25 | 25 |
| Orders | 400,000 | 396,206 |
| Sales Details | 1,005,000 | 985,740 |
| **Total** | **1,456,525** | **1,431,968** |

### Data Quality Results

The latest pipeline execution produced the following results:

| Dataset | Source Rows | Silver Rows | Rejected Rows | Duplicates Removed |
|---|---:|---:|---:|---:|
| Customers | 50,500 | 50,000 | 0 | 500 |
| Products | 1,000 | 997 | 3 | 0 |
| Stores | 25 | 25 | 0 | 0 |
| Orders | 400,000 | 396,206 | 3,794 | 0 |
| Sales Details | 1,005,000 | 985,740 | 14,208 | 5,052 |

### Data Reconciliation

All five datasets passed data quality reconciliation.

| Dataset | Difference | Status |
|---|---:|---|
| Customers | 0 | PASS |
| Products | 0 | PASS |
| Stores | 0 | PASS |
| Orders | 0 | PASS |
| Sales Details | 0 | PASS |

The reconciliation formula is:

```text
Source Rows =
Silver Rows +
Rejected Rows +
Duplicates Removed
```

All records are accounted for without unexplained differences.

---

## ⭐ 6. Gold Layer – Dimensional Modelling

The Gold layer follows a Star Schema design.

### Dimension Tables

- `gold.dim_customers`
- `gold.dim_products`
- `gold.dim_stores`
- `gold.dim_date`

### Fact Table

- `gold.fact_sales`

### Fact Table Grain

One row in `FACT_SALES` represents one order line.

The fact table connects customer, product, store and date dimensions using surrogate keys.

### Gold Layer Record Counts

| Gold Table | Records |
|---|---:|
| dim_customers | 50,800 |
| dim_products | 1,000 |
| dim_stores | 25 |
| dim_date | 1,461 |
| fact_sales | 985,740 |

**Note:** The customer dimension includes historical customer versions maintained through SCD Type 2. Therefore, its row count is higher than the number of distinct business customers.

---

## 🔄 7. Incremental Processing and SCD Type 2

The project supports incremental customer updates.

The incremental process:

1. Generates customer update records.
2. Identifies changed customer information.
3. Checks whether the batch has already been processed.
4. Closes previous customer versions.
5. Inserts new customer versions.
6. Maintains historical customer information.

### SCD Type 2 Validation

A successful incremental batch processed 200 customer updates.

| Operation | Records |
|---|---:|
| Customers Processed | 200 |
| Old Versions Closed | 200 |
| New Versions Inserted | 200 |

SCD Type 2 maintains customer history instead of simply overwriting previous information.

The pipeline also prevents duplicate processing when an incremental batch is executed more than once.

---

## 📝 8. Pipeline Auditing

The project maintains pipeline execution records in:

`audit.pipeline_runs`

The audit table tracks:

- Pipeline Run ID
- Pipeline Name
- Execution Status
- Start Time
- End Time
- Records Processed
- Records Inserted
- Records Updated
- Error Messages

### Latest Full Pipeline Execution

The latest successful full pipeline execution was recorded as follows:

| Metric | Result |
|---|---:|
| Audit Run ID | 17 |
| Pipeline Status | SUCCESS |
| Records Processed | 985,740 |
| Records Inserted | 0 |
| Records Updated | 0 |

The zero insert and update counts indicate that the existing Gold records did not require additional changes during this execution.

### Audit Verification

| Audit Run ID | Status | Result |
|---|---|---|
| 16 | FAILED | Failure recorded with error message |
| 17 | SUCCESS | Successful execution recorded |

The failed run was retained in the audit table, while the successful run had no error message.

This demonstrates pipeline execution tracking and error logging.

---

## 🔁 9. Pipeline Idempotency

Idempotency ensures that repeated pipeline execution does not introduce unexpected duplicate records or changes.

Two consecutive full pipeline executions were tested.

| Test | Audit Run ID |
|---|---:|
| First Execution | 14 |
| Second Execution | 15 |

### Test Results

- No unexpected duplicate fact records.
- No unexpected dimension records.
- Gold table row counts remained unchanged.
- No unexpected changes occurred during repeated execution.

**Result: Idempotency test passed.**

The latest full pipeline execution also processed the existing sales records without inserting duplicate fact records.

---

## 📈 10. Power BI Dashboards

The BrightCart project includes three interactive Power BI report pages.

### Page 1 – Executive Summary

Provides an overview of overall retail business performance.

Key KPIs and visualisations:

- Total Revenue
- Total Profit
- Total Orders
- Average Order Value
- Profit Margin
- Monthly Revenue Trend
- Revenue by Product Category

### Page 2 – Products & Discounts

Focuses on product sales and discount performance.

Key KPIs and visualisations:

- Products Sold
- Total Discount
- Revenue by Category
- Top Products by Net Revenue

### Page 3 – Customers & Stores

Provides insights into customer and store performance.

Key KPIs and visualisations:

- Total Customers
- Revenue by Region
- Revenue by Store
- Region Slicer
- Store Slicer
- Date Slicer

### Dashboard Purpose

The three report pages help users:

- Understand overall business performance.
- Identify top-performing products.
- Analyse discount impact.
- Understand customer and regional performance.
- Compare store performance.
- Explore sales trends over time.

The dashboards connect to the analytics-ready Gold layer in PostgreSQL.

---

## 📌 11. Final Project Results

| Metric | Result |
|---|---:|
| Total Customers | 50,000 |
| Total Products | 1,000 |
| Total Stores | 25 |
| Total Sales Lines | 985,740 |
| Total Quantity Sold | 2,960,407 |

The total net revenue is available in the Power BI dashboard and Gold-layer analysis.

---

## ⚙️ 12. Installation and Setup

### Step 1 – Clone the Repository

```bash
git clone https://github.com/Annmariyajoby/retail_data_engineering.git
```

### Step 2 – Navigate to the Project

```bash
cd retail_data_engineering
```

### Step 3 – Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4 – Activate the Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5 – Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6 – Configure PostgreSQL

1. Create the required PostgreSQL database.
2. Execute the database creation SQL scripts.
3. Configure database connection details in a local `.env` file.
4. Use `.env.example` as the configuration template.

Do not upload `.env` or database passwords to GitHub.

### Step 7 – Generate Retail Data

```bash
python python/generate_data.py
```

### Step 8 – Run the Complete Pipeline

```bash
python python/run_pipeline.py
```

### Step 9 – Run Incremental Processing

```bash
python python/run_pipeline.py --incremental --date YYYY-MM-DD
```

Replace `YYYY-MM-DD` with the required batch date.

**Important:** The database schema and required input data must be prepared before running the pipeline. The final Power BI dashboards use the Gold tables in PostgreSQL.

---

## 📚 13. Project Documentation

Additional documentation is available in the `docs/` folder.

| File | Description |
|---|---|
| `project_documentation.md` | Complete project documentation and data modelling questions |
| `data_quality_report.md` | Data cleaning and quarantine results |
| `architecture.png` | Overall project architecture |
| `data_model.png` | Data model diagram |

SQL scripts are available in the `sql/` folder.

---

## 🎯 14. Key Learning Outcomes

Through this project, I gained practical experience in:

- Python-based data engineering.
- Synthetic retail data generation.
- CSV ingestion and bulk processing.
- PostgreSQL database management.
- Data cleaning and quality validation.
- Medallion Architecture.
- Parquet data processing.
- SQL and dimensional modelling.
- Star Schema design.
- Surrogate keys.
- SCD Type 2 customer history tracking.
- Incremental data pipelines.
- Pipeline auditing and idempotency.
- Power BI dashboard development.
- Git and GitHub version control.

---

## 👩‍💻 15. Author

**Annmariya Joby**

Project: BrightCart – Retail Data Engineering Platform

GitHub Repository:

https://github.com/Annmariyajoby/retail_data_engineering

---

## 🏁 16. Project Status

**Project Implementation Completed – Final Pipeline Execution and Data Quality Validation Successful.**

The BrightCart project demonstrates an end-to-end retail data engineering workflow, from synthetic data generation and ingestion to data transformation, dimensional modelling, incremental processing, auditing and interactive business intelligence dashboards.
