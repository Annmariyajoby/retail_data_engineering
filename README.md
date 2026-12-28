# 🛒 BrightCart – Retail Data Engineering Platform

An end-to-end Retail Data Engineering Platform built using Python, Pandas, PostgreSQL, SQL and Power BI.

The project demonstrates how raw retail data can be generated, ingested, cleaned, transformed, modelled and analysed through a structured data engineering pipeline.

---

## 📌 Project Overview

BrightCart is a retail data engineering project designed to process synthetic retail datasets and transform them into analytics-ready data.

The platform implements a Medallion Architecture consisting of Bronze, Silver and Gold layers, with incremental processing, data quality validation, SCD Type 2 customer history tracking, pipeline auditing and an interactive Power BI dashboard.

### Project Objectives

- Generate realistic synthetic retail datasets.
- Load CSV data into PostgreSQL.
- Implement Bronze, Silver and Gold data layers.
- Identify and handle duplicate, missing and invalid records.
- Build a dimensional star schema.
- Implement incremental data processing.
- Track customer history using SCD Type 2.
- Maintain pipeline execution records.
- Develop an interactive Power BI dashboard.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Data generation and pipeline development |
| Pandas | Data cleaning and transformation |
| NumPy | Numerical operations |
| Faker | Synthetic retail data generation |
| PyArrow | Parquet file processing |
| PostgreSQL 16 | Database and Gold layer |
| SQL | Data modelling and analysis |
| psycopg2 | Python–PostgreSQL connection |
| python-dotenv | Secure database configuration |
| Power BI Desktop | Interactive dashboard |
| Git & GitHub | Version control |

---

## 🏗️ Project Architecture

The project follows the Medallion Architecture.

### Data Flow

CSV Data Generation → Bronze Layer → Silver Layer → Gold Layer → Power BI Dashboard

### Bronze Layer – Raw Data

- Stores original source CSV files.
- Maintains batch-based ingestion.
- Preserves raw data without modification.
- Tracks batch ID and ingestion information.

### Silver Layer – Cleaned Data

- Removes duplicate records.
- Handles missing and invalid values.
- Performs data validation.
- Converts cleaned datasets into Parquet format.
- Stores rejected records in the quarantine folder with rejection reasons.

### Gold Layer – Analytics

- Stores business-ready data in PostgreSQL.
- Implements a dimensional star schema.
- Uses surrogate keys.
- Implements SCD Type 2 for customer city changes.
- Supports incremental data processing.

---

## 📂 Project Structure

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
│   ├── data_quality.py
│   ├── generate_incremental.py
│   ├── apply_customer_scd2.py
│   ├── silver_to_gold.py
│   ├── gold_loading.py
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
├── powerbi/
│   └── retail_dashboard.pbix
│
├── reports/
│   ├── BrightCart_Dashboard_Project.pbix
│   └── BrightCart_Dashboard.pbix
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

Note: Generated data, environment files and virtual environments are excluded from Git where appropriate. The Gold layer is stored in PostgreSQL rather than as local files.

---

## 📊 Dataset Description

The project generates five synthetic retail datasets.

| Dataset | Generated Records | Cleaned Records |
|---|---:|---:|
| Customers | 50,500 | 50,000 |
| Products | 1,000 | 997 |
| Stores | 25 | 25 |
| Orders | 400,000 | 396,206 |
| Sales Details | 1,005,000 | 985,740 |

### Data Quality and Quarantine

| Dataset | Quarantined Records |
|---|---:|
| Customers | 500 |
| Products | 3 |
| Stores | 0 |
| Orders | 3,794 |
| Sales Details | 19,260 |

Rejected records are stored separately in the quarantine layer for further inspection.

The Gold product dimension contains 1,000 products after the final product additions.

---

## ⭐ Gold Layer – Star Schema

The Gold layer contains five analytical tables.

### Dimension Tables

- `gold.dim_customers`
- `gold.dim_products`
- `gold.dim_stores`
- `gold.dim_date`

### Fact Table

- `gold.fact_sales`

**FACT_SALES grain:** One row represents one order line.

The fact table connects customer, product, store and date dimensions through surrogate keys.

### Final Gold Layer Record Counts

| Gold Table | Records |
|---|---:|
| dim_customers | 50,800 |
| dim_products | 1,000 |
| dim_stores | 25 |
| dim_date | 1,461 |
| fact_sales | 985,740 |

The customer dimension contains historical versions maintained through SCD Type 2.

---

## 🔄 Incremental Processing and SCD Type 2

The project supports incremental customer updates.

The incremental process:

1. Generates customer updates.
2. Identifies changed customer records.
3. Closes previous customer versions.
4. Inserts new customer versions.
5. Maintains historical customer information.

### SCD Type 2 Validation

A successful incremental batch processed 200 customer updates.

| Operation | Records |
|---|---:|
| Customers processed | 200 |
| Old versions closed | 200 |
| New versions inserted | 200 |

The pipeline also checks whether a batch has already been applied to prevent duplicate processing.

---

## 📝 Pipeline Auditing and Idempotency

The project maintains pipeline execution records in:

`audit.pipeline_runs`

The audit process tracks:

- Pipeline run ID
- Pipeline type
- Batch date
- Execution status
- Records processed
- Records inserted
- Records updated

### Idempotency Testing

Two consecutive full pipeline executions were tested.

| Test | Audit Run ID |
|---|---:|
| First execution | 14 |
| Second execution | 15 |

Results:

- No unexpected duplicate fact records.
- No unexpected dimension records.
- Gold table row counts remained unchanged.
- No unexpected changes occurred during repeated execution.

**Result: Idempotency test passed.**

---

## 📈 Power BI Dashboard

The final Power BI submission is:

`reports/BrightCart_Dashboard_Project.pbix`

The dashboard contains three report pages.

### Page 1 – Executive Summary

- Total Revenue
- Total Profit
- Total Orders
- Average Order Value
- Profit Margin
- Monthly Revenue Trend
- Revenue by Product Category

### Page 2 – Products & Discounts

- Products Sold
- Total Discount
- Revenue by Category
- Top Products by Net Revenue

### Page 3 – Customers & Stores

- Total Customers
- Revenue by Region
- Revenue by Store
- Region, Store and Date slicers

The dashboard provides interactive business insights through KPIs, charts and slicers.

---

## 📌 Final Project Results

| Metric | Result |
|---|---:|
| Total Customers | 50,000 |
| Total Products | 1,000 |
| Total Stores | 25 |
| Total Sales Lines | 985,740 |
| Total Quantity Sold | 2,960,407 |
| Total Net Revenue | 70,969,882,159.75 |

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Annmariyajoby/retail_data_engineering.git
```

### 2. Navigate to the Project

```bash
cd retail_data_engineering
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure PostgreSQL

Create the PostgreSQL database and configure the connection details in a local `.env` file using `.env.example` as a template.

Do not upload `.env` or database passwords to GitHub.

### 7. Generate Retail Data

```bash
python python/generate_data.py
```

### 8. Run the Pipeline

```bash
python python/run_pipeline.py
```

For incremental processing:

```bash
python python/run_pipeline.py --incremental --date YYYY-MM-DD
```

Replace `YYYY-MM-DD` with the required batch date.

**Note:** The database schema and required input data must be prepared before running the pipeline. The final Power BI dashboard uses the Gold tables in PostgreSQL.

---

## 📚 Project Documentation

Additional project documentation is available in the `docs/` folder:

- `project_documentation.md` – Complete project documentation and six data-modelling questions with answers.
- `data_quality_report.md` – Data cleaning and quarantine results.
- `architecture.png` – Overall project architecture.
- `data_model.png` – Data model diagram.

SQL scripts are available in the `sql/` folder.

---

## 🎯 Key Learning Outcomes

Through this project, I gained practical experience in:

- Python-based data engineering.
- CSV ingestion and PostgreSQL bulk loading.
- Data cleaning and quality validation.
- Medallion Architecture.
- Parquet data processing.
- SQL and dimensional modelling.
- Star schema design.
- Surrogate keys and SCD Type 2.
- Incremental data pipelines.
- Pipeline auditing and idempotency.
- Power BI dashboard development.
- Git and GitHub version control.

---

## 👩‍💻 Author

**Annmariya Joby**

Project: BrightCart – Retail Data Engineering Platform

GitHub Repository:

https://github.com/Annmariyajoby/retail_data_engineering

---

## 🏁 Project Status

**Completed – Final Power BI dashboard and project documentation submitted to GitHub.**