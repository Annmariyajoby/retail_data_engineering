# BrightCart – Retail Data Engineering Project

## Project Overview

BrightCart is a fictional retail company. This project focuses on building an end-to-end retail data engineering platform using Python, PostgreSQL, SQL, data modelling, and Power BI.

The platform processes retail data through different layers, performs data cleaning and validation, stores structured data in a dimensional model, and presents business insights through an interactive Power BI dashboard.

## Project Objectives

- Generate realistic retail datasets using Python.
- Ingest raw data into PostgreSQL.
- Perform data quality checks using SQL.
- Clean and transform data using Python and Pandas.
- Organise data into Bronze, Silver, and Gold layers.
- Design a Star Schema for analytical reporting.
- Build fact and dimension tables.
- Implement incremental data processing.
- Apply Slowly Changing Dimension Type 2 (SCD Type 2).
- Develop an interactive Power BI dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data generation, ingestion, and cleaning |
| Pandas | Data manipulation and transformation |
| NumPy | Numerical operations |
| Faker | Synthetic retail data generation |
| PostgreSQL | Relational database and data storage |
| SQL | Data validation, transformation, and modelling |
| PyArrow | Parquet file processing |
| Power BI | Data visualisation and reporting |
| Git | Version control |
| GitHub | Project hosting |
| VS Code | Development environment |

## Project Structure

```text
retail_data_engineering/
│
├── data/
│   ├── source/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── quarantine/
│   └── incremental/
│
├── python/
│   ├── generate_data.py
│   ├── ingestion.py
│   ├── cleaning.py
│   ├── bronze_to_silver.py
│   ├── silver_to_gold.py
│   ├── generate_incremental.py
│   ├── apply_customer_scd2.py
│   ├── data_quality.py
│   └── run_pipeline.py
│
├── sql/
│   ├── database_creation.sql
│   ├── basic_queries.sql
│   ├── advanced_queries.sql
│   ├── dim_date.sql
│   ├── dimensional_model.sql
│   ├── load_dimensions.sql
│   └── load_fact_sales.sql
│
├── diagrams/
│   └── BrightCart_Star_Schema.pbix
│
├── reports/
│   ├── BrightCart_Dashboard.pbix
│   └── retail__data_engineering.pbix
│
├── .gitignore
├── README.md
└── requirements.txt
```

*Note: This structure highlights the main project components. Actual filenames and folders may vary slightly.*

## Dataset Description

The project uses five retail datasets:

| Dataset | Description |
|---|---|
| Customers | Customer details |
| Products | Product information |
| Stores | Store information |
| Orders | Customer order details |
| Sales Details | Individual sales transaction details |

The datasets contain customer, product, store, order, and transaction information used throughout the data engineering pipeline.

## Data Engineering Workflow

### 1. Data Generation

- Generated synthetic retail datasets using Python.
- Created customer, product, store, order, and sales transaction records.
- Used Faker for realistic data generation.
- Used a fixed seed for reproducibility.
- Generated approximately one million sales detail records.

### 2. Data Ingestion

- Loaded raw CSV files into PostgreSQL.
- Created staging tables.
- Used Python for data ingestion.
- Organised the raw data for further processing.

### 3. Data Quality Checks

Performed SQL-based data validation to identify:

- Missing values.
- Duplicate records.
- Invalid data.
- Incorrect data types.
- Referential integrity issues.
- Invalid quantities and dates.

### 4. Data Cleaning and Transformation

- Used Python and Pandas for data cleaning.
- Handled missing and invalid values.
- Applied data type conversions.
- Removed duplicate records.
- Separated rejected records into a quarantine layer.
- Stored cleaned data in Parquet format in the Silver layer.

### 5. Medallion Architecture

Implemented the Bronze, Silver, and Gold data architecture.

| Layer | Purpose |
|---|---|
| Bronze | Stores raw ingested data |
| Silver | Stores cleaned and validated data |
| Gold | Stores structured analytical data |

The Gold layer is implemented using PostgreSQL schemas and dimensional tables.

### 6. Data Modelling

Designed a Star Schema for analytical reporting.

The Gold layer contains the following tables:

**Dimension Tables**

- `gold.dim_customers`
- `gold.dim_products`
- `gold.dim_stores`
- `gold.dim_date`

**Fact Table**

- `gold.fact_sales`

The fact table stores sales transaction details at one row per order line and connects to the dimension tables using their respective keys.

This structure supports efficient analytical queries and Power BI reporting.

### 7. Incremental Processing and SCD Type 2

Implemented incremental data processing to handle customer updates.

- Generated incremental customer update batches.
- Processed 200 customer updates in a successful batch.
- Closed 200 previous customer records.
- Inserted 200 new customer records.
- Maintained customer history using Slowly Changing Dimension Type 2.
- Recorded pipeline execution details in the audit table.

**Result:** Incremental customer updates and historical tracking were successfully implemented.

### 8. Automated Data Pipeline

Developed an automated pipeline using Python.

The pipeline coordinates:

- Data generation.
- Data ingestion.
- Data cleaning.
- Silver layer processing.
- Gold layer loading.
- Incremental processing.
- Audit logging.

The `run_pipeline.py` script executes the pipeline steps.

### 9. Power BI Dashboard

Connected Power BI to PostgreSQL and imported the Gold layer tables.

Created an interactive retail sales dashboard with three report pages:

1. Executive Summary
2. Products and Discounts
3. Customers and Stores

**Key Performance Indicators**

- Total Customers
- Total Products
- Total Sales
- Total Quantity Sold
- Total Revenue

**Dashboard Visualisations**

- Monthly Revenue Trend
- Top 10 Products
- Revenue by Region
- Revenue by Product Category
- Customer and Store Analysis

Interactive slicers allow users to explore the dashboard using different filters.

## Data Quality Validation

Data quality checks were performed on the PostgreSQL staging tables and compared with the generated data manifest.

| Data Quality Check | Manifest Expected | SQL Observed |
|---|---:|---:|
| Missing customer IDs | 2,000 | 2,000 |
| Invalid store references | 1,200 | 1,200 |
| Invalid quantities | 2,000 | 2,008 |
| Invalid order dates | 1,200 | 1,200 |
| Duplicate transactions | 5,000 | 5,118 extra duplicate rows |

**Observations:**

- Eight additional invalid quantity rows were detected.
- SQL identified 5,116 duplicate groups and 5,118 extra duplicate rows.
- The duplicate comparison requires further investigation because the manifest and SQL checks may use different definitions.
- These differences were documented rather than modifying data simply to force the results to match.

## Pipeline Idempotency Testing

The pipeline was executed twice consecutively to verify idempotency.

Both executions completed successfully.

| Metric | Run 1 | Run 2 |
|---|---:|---:|
| Audit Run ID | 14 | 15 |
| Records Processed | 0 | 0 |
| Records Inserted | 0 | 0 |
| Records Updated | 0 | 0 |

### Gold Table Validation

| Gold Table | Before | After Run 1 | After Run 2 |
|---|---:|---:|---:|
| dim_customers | 50,800 | 50,800 | 50,800 |
| dim_products | 1,000 | 1,000 | 1,000 |
| dim_stores | 25 | 25 | 25 |
| dim_date | 1,461 | 1,461 | 1,461 |
| fact_sales | 985,740 | 985,740 | 985,740 |

**Result:** Both pipeline executions completed successfully without unexpected changes to Gold table row counts or additional record insertions.

This test verifies idempotency for repeated executions when no new data is available.

## Dashboard Results

The following results were verified against the PostgreSQL Gold layer and Power BI dashboard.

| KPI | Result |
|---|---:|
| Gold Customer Dimension Records | 50,800 |
| Total Products | 1,000 |
| Total Sales Lines | 985,740 |
| Total Quantity Sold | 2,960,407 |
| Total Revenue | 70,969,882,159.75 |

**Note:** The Gold customer dimension includes historical records maintained through SCD Type 2. Therefore, its row count differs from the 50,000 cleaned customer records in the Silver layer.

## How to Run the Project

### Requirements

Install the following software:

- Python 3.11 or later
- PostgreSQL 16
- Visual Studio Code
- Power BI Desktop
- Git

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Project Execution

1. Generate retail datasets using the Python data generation script.
2. Create the PostgreSQL database and staging tables.
3. Run the ingestion script to load the datasets.
4. Execute SQL scripts for data validation and analysis.
5. Run the cleaning and transformation process.
6. Create the Bronze and Silver layers.
7. Load the Gold dimension and fact tables.
8. Run the incremental processing scripts when required.
9. Execute the automated pipeline.
10. Connect Power BI to PostgreSQL and explore the dashboard.

## Project Outcomes

- Developed an end-to-end retail data engineering workflow.
- Generated and processed large retail datasets.
- Performed data ingestion, cleaning, and validation.
- Implemented Bronze, Silver, and Gold data layers.
- Designed and implemented a Star Schema.
- Created fact and dimension tables in PostgreSQL.
- Implemented incremental data processing.
- Applied SCD Type 2 for customer history tracking.
- Developed pipeline audit logging.
- Tested pipeline idempotency.
- Created an interactive Power BI dashboard.
- Used Git and GitHub for project version control.

## Conclusion

The BrightCart Retail Data Engineering Project provided practical experience in data engineering concepts, including data generation, ingestion, cleaning, transformation, relational database management, dimensional modelling, incremental processing, and business intelligence.

The completed platform transforms raw retail data into structured analytical data that can be used to understand sales performance and support business decision-making.

---

**Project:** BrightCart – Retail Data Engineering Project

**Repository:** [GitHub – Retail Data Engineering](https://github.com/Annmariyajoby/retail_data_engineering)