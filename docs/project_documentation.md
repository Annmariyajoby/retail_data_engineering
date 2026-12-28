# BrightCart – Retail Data Engineering Platform

## 1. Project Overview

BrightCart is a Retail Data Engineering Platform developed to generate, ingest, clean, transform, and analyse retail sales data.

The project demonstrates an end-to-end data engineering workflow using Python, PostgreSQL, SQL, Pandas, Parquet, and Power BI.

## 2. Project Objectives

- Generate realistic retail datasets.
- Load CSV files into PostgreSQL.
- Perform data quality checks.
- Identify and handle duplicate, missing, and invalid records.
- Implement Bronze, Silver, and Gold data layers.
- Design a dimensional model using a star schema.
- Implement incremental processing.
- Apply Slowly Changing Dimension Type 2 (SCD Type 2).
- Build an interactive Power BI dashboard.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data generation and pipeline development |
| Pandas | Data cleaning and transformation |
| NumPy | Data processing |
| Faker | Synthetic data generation |
| PyArrow | Parquet file processing |
| PostgreSQL | Data storage |
| SQL | Data analysis and modelling |
| psycopg2 | PostgreSQL connectivity |
| python-dotenv | Environment variable management |
| Power BI | Data visualisation |
| Git and GitHub | Version control |

## 4. Data Sources

The project generates five main CSV datasets:

1. Customers
2. Orders
3. Products
4. Sales Details
5. Stores

A manifest file is also generated to record dataset information.

## 5. Data Architecture

The project follows the Medallion Architecture.

### Bronze Layer
- Stores raw source data.
- Preserves original CSV records.
- Organises data by ingestion batch.

### Silver Layer
- Cleans and validates data.
- Removes duplicate records.
- Handles missing and invalid values.
- Stores cleaned datasets in Parquet format.
- Sends rejected records to the quarantine folder.

### Gold Layer
- Stores analytics-ready data in PostgreSQL.
- Uses a star schema.
- Contains fact and dimension tables.

## 6. Database Design

The Gold schema contains:

### Dimension Tables
- DIM_CUSTOMERS
- DIM_PRODUCTS
- DIM_STORES
- DIM_DATE

### Fact Table
- FACT_SALES

The grain of FACT_SALES is one row per order line.

Customer history is maintained using Slowly Changing Dimension Type 2.

## 7. Data Quality

Data quality checks include:

- Duplicate record identification.
- Missing value validation.
- Invalid record identification.
- Data type validation.
- Referential integrity checks.
- Quarantine management.

Rejected records are stored separately with rejection reasons.

## 8. Incremental Data Processing

The project supports incremental customer updates.

The incremental workflow:

1. Generate customer updates.
2. Create a batch folder.
3. Generate a manifest.
4. Validate incoming records.
5. Apply SCD Type 2 changes.
6. Record pipeline execution details.

SCD Type 2 maintains historical customer information by closing old records and inserting new versions.

## 9. Pipeline Execution and Auditing

The pipeline is orchestrated using `run_pipeline.py`.

The audit process records pipeline execution information in:

`audit.pipeline_runs`

Pipeline logs are maintained in the logs folder.

Idempotency checks help prevent duplicate processing when the same batch is applied again.

## 10. Power BI Dashboard

The BrightCart dashboard is developed using Power BI Desktop.

The dashboard provides retail business insights through:

- Total Orders
- Total Products Sold
- Total Customers
- Total Revenue
- Monthly Revenue Trends
- Product Performance
- Customer Analysis
- Store Analysis

The Gold layer is used as the analytics data source.

## 11. Project Folder Structure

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
│   ├── silver_to_gold.py
│   ├── generate_incremental.py
│   ├── apply_customer_scd2.py
│   ├── run_pipeline.py
│   └── db.py
│
├── sql/
│   ├── basic_queries.sql
│   ├── advanced_queries.sql
│   ├── dimensional_model.sql
│   ├── dim_date.sql
│   ├── load_dimensions.sql
│   ├── load_fact_sales.sql
│   └── data_quality_checks.sql
│
├── powerbi/
│   └── retail_dashboard.pbix
│
├── reports/
├── diagrams/
├── docs/
│   ├── project_documentation.md
│   ├── architecture.png
│   ├── data_model.png
│   └── data_quality_report.md
│
├── logs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 12. Project Outcome

The BrightCart project demonstrates an end-to-end retail data engineering solution.

It integrates data generation, ingestion, data cleaning, quality validation, dimensional modelling, incremental processing, historical data management, auditing, and business intelligence reporting.

The final outcome is an analytics-ready retail data platform supported by an interactive Power BI dashboard.



## Data Modelling Questions and Answers

### 1. What is the grain of FACT_SALES, and what would go wrong if you chose order level instead?

The grain of FACT_SALES is one row per order line. This means each product item in an order is stored as a separate record. If I chose order-level grain, product-level details, quantities and discounts could be lost or incorrectly aggregated.

### 2. Why do the Gold tables use surrogate keys instead of source IDs?

Surrogate keys are unique identifiers generated in the data warehouse. They help maintain relationships between tables and support historical tracking. Source IDs are retained for identifying and tracing the original records.

### 3. What is the difference between a fact table and a dimension table? Give an example of each from your model.

A fact table stores measurable business transactions, such as quantity, revenue and profit. In my project, FACT_SALES is the fact table.

Dimension tables store descriptive information used for analysis. Examples include DIM_CUSTOMERS, DIM_PRODUCTS, DIM_STORES and DIM_DATE.

### 4. Why is a star schema easier to report on than normalised staging tables?

A star schema makes reporting easier because the fact table connects directly to dimension tables. It reduces complicated joins, simplifies queries and improves the organisation of data for Power BI reporting.

### 5. How did you implement SCD Type 2 for customer city, and what would SCD Type 1 have done differently?

I implemented SCD Type 2 to maintain customer city history. When a customer's city changes, the previous record is closed by updating its effective end date and current status. A new record is inserted with the updated city and a new surrogate key.

SCD Type 1 would simply overwrite the old city without preserving the previous value.

### 6. How do you make sure a fact row links to the correct version of a customer?

I use the customer business ID and the order date to identify the customer dimension record that was valid when the order occurred. The corresponding CUSTOMER_KEY is stored in FACT_SALES. This ensures historical sales remain connected to the correct customer version.