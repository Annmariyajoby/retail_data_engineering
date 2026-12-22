# BrightCart – Retail Data Engineering Platform

## Project Overview

BrightCart is a fictional retail company data engineering project developed to demonstrate a complete data processing and analytics workflow.

The project focuses on generating retail datasets, loading data into PostgreSQL, identifying and handling data quality issues, transforming raw data into structured datasets, designing a Gold-layer star schema, and developing an interactive Power BI dashboard.

The platform helps transform raw retail data into meaningful business insights.

## Project Objectives

- Generate realistic retail datasets using Python.
- Load CSV files into PostgreSQL using bulk data ingestion.
- Practise SQL queries for data analysis and data quality checks.
- Identify and handle duplicate, missing and invalid records.
- Clean and transform data using Pandas.
- Create Bronze, Silver and Gold data layers.
- Design a star schema for analytical reporting.
- Develop an interactive Power BI dashboard.

## Technologies and Tools

| Technology | Purpose |
|---|---|
| Python 3.11 | Data generation and processing |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Faker | Synthetic data generation |
| PostgreSQL 16 | Relational database |
| SQL | Data analysis and querying |
| Psycopg2 | Python-PostgreSQL connection |
| PyArrow | Parquet file handling |
| VS Code | Python development |
| pgAdmin | Database management |
| Power BI Desktop | Data visualization |
| Git and GitHub | Version control |

## Dataset Description

Five retail datasets are generated:

| Dataset | Description | Generated Rows |
|---|---|---:|
| customers.csv | Customer information | 50,500 |
| products.csv | Product information | 1,000 |
| stores.csv | Store information | 25 |
| orders.csv | Customer order information | 400,000 |
| sales_details.csv | Individual sales transactions | 1,005,000 |

The datasets contain intentionally introduced data quality issues to simulate real-world retail data problems.

Examples include:
- Duplicate customer records.
- Inconsistent city names.
- Missing customer IDs.
- Invalid dates.
- Invalid store references.
- Zero or invalid quantities.
- Incorrect product prices.
- Duplicate sales transactions.

A `_manifest.json` file records the random seed, dataset row counts and injected data quality issues.

## Project Folder Structure

```text
retail_data_engineering/
│
├── data/
│   ├── source/
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   ├── stores.csv
│   │   ├── orders.csv
│   │   ├── sales_details.csv
│   │   └── _manifest.json
│   │
│   ├── bronze/
│   │
│   ├── silver/
│   │   ├── customers.parquet
│   │   ├── products.parquet
│   │   ├── stores.parquet
│   │   ├── orders.parquet
│   │   └── sales_details.parquet
│   │
│   └── quarantine/
│
├── python/
│   ├── generate_data.py
│   ├── ingestion.py
│   ├── cleaning.py
│   └── gold_loading.py
│
├── sql/
│   ├── database_creation.sql
│   ├── basic_queries.sql
│   ├── advanced_queries.sql
│   └── gold_schema.sql
│
├── reports/
│   └── retail__data_engineering.pbix
│
├── .venv/
├── README.md
└── requirements.txt
```

## Data Engineering Workflow

### 1. Database Creation

- Created a PostgreSQL database named `retail_db`.
- Designed five staging tables: customers, products, stores, orders and sales_details.
- Created the staging schema.
- Used SQL scripts to define the database structure.

Script: `sql/database_creation.sql`

### 2. Data Generation

- Used Python, Faker and NumPy to generate synthetic retail datasets.
- Generated customers, products, stores, orders and sales transactions.
- Introduced intentional data quality issues.
- Saved the datasets as CSV files.
- Generated `_manifest.json` to record dataset information.

Script: `python/generate_data.py`

### 3. Data Ingestion

- Connected Python to PostgreSQL using Psycopg2.
- Used PostgreSQL COPY through `copy_expert` for bulk data loading.
- Loaded all five CSV files into the staging schema.
- Verified the loaded row counts against the manifest.

Script: `python/ingestion.py`

### 4. SQL Analysis

Basic SQL analysis was performed using:

Script: `sql/basic_queries.sql`

Topics included:
- SELECT and WHERE.
- ORDER BY and DISTINCT.
- GROUP BY and HAVING.
- Aggregate functions.
- NULL handling.
- CASE WHEN.
- Data quality issue detection.

Advanced SQL analysis was performed using:

Script: `sql/advanced_queries.sql`

Topics included:
- Monthly revenue analysis.
- Top-selling products.
- Customer rankings.
- Month-over-month revenue growth.
- Running totals.
- Joins and CTEs.
- Indexing and query performance analysis.

### 5. Data Cleaning and Transformation

- Read source CSV files using Pandas.
- Removed duplicate customer records.
- Standardized email addresses and city names.
- Handled missing and invalid values.
- Validated dates, quantities and product references.
- Removed duplicate sales transactions.
- Separated invalid records into quarantine files.
- Saved cleaned datasets in Parquet format.

Cleaned datasets were stored in the Silver layer.

Script: `python/cleaning.py`

### 6. Gold Data Modelling

Designed a star schema in PostgreSQL.

Dimension tables:
- gold.dim_customers
- gold.dim_products
- gold.dim_stores
- gold.dim_date

Fact table:
- gold.fact_sales

The fact table contains sales measures such as quantity, unit price, gross revenue, discount amount and net revenue.

Script: `sql/gold_schema.sql`

Cleaned Silver datasets were loaded into the Gold tables using:

`python/gold_loading.py`

### 7. Power BI Dashboard

Power BI Desktop was connected to the PostgreSQL database to import the Gold tables.

The interactive dashboard includes:

**Key Performance Indicators**
- Total Revenue
- Total Orders
- Total Products Sold
- Total Customers

**Visualizations**
- Monthly Revenue Trend
- Top 10 Best-Selling Products
- Revenue by Product Category
- Revenue by Region
- Store Performance by Revenue
- Revenue by Customer Segment

**Interactive Filters**
- Year
- Month
- Region
- Product Category

The dashboard provides a visual overview of retail sales performance.

## Prerequisites

Install the following before running the project:

- Python 3.11
- PostgreSQL 16
- pgAdmin
- Visual Studio Code
- Power BI Desktop
- Git

## Installation and Execution

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
cd retail_data_engineering
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the Database

- Open pgAdmin.
- Create a database named `retail_db`.
- Execute `sql/database_creation.sql` to create the staging tables.

### Step 5: Generate Retail Datasets

```bash
python python/generate_data.py
```

The CSV files and manifest will be saved in `data/source/`.

### Step 6: Load Data into PostgreSQL

```bash
python python/ingestion.py
```

The five source datasets will be loaded into the staging schema.

### Step 7: Perform SQL Analysis

Execute the following scripts in pgAdmin:

- `sql/basic_queries.sql`
- `sql/advanced_queries.sql`

### Step 8: Clean and Transform Data

```bash
python python/cleaning.py
```

The cleaned datasets will be saved in `data/silver/`, and invalid records will be stored in `data/quarantine/`.

### Step 9: Create Gold Tables

Execute:

`sql/gold_schema.sql`

This creates the Gold schema, dimension tables, fact table and date dimension.

### Step 10: Load Gold Data

```bash
python python/gold_loading.py
```

The cleaned Silver datasets will be loaded into the Gold tables.

### Step 11: Open the Power BI Dashboard

- Open Power BI Desktop.
- Connect to PostgreSQL.
- Server: `localhost`
- Database: `retail_db`
- Import the five Gold tables.
- Verify the relationships.
- Create the required DAX measures and visualizations.
- Save the dashboard as a `.pbix` file in the `reports/` folder.

## Expected Project Outcome

The completed project demonstrates a complete retail data engineering workflow, including:

- Synthetic retail data generation.
- PostgreSQL data ingestion.
- SQL-based data analysis.
- Data quality validation.
- Python-based data cleaning.
- Bronze, Silver and Gold data organization.
- Star schema modelling.
- Interactive Power BI reporting.

## Conclusion

The Retail Data Engineering Platform demonstrates how raw retail data can be generated, ingested, cleaned, transformed, stored and visualized using modern data engineering tools.

The project provides practical experience in Python programming, database management, SQL analysis, data modelling, data pipelines and business intelligence.

---

**Project Domain:** Data Engineering  
**Organization:** CCS Technologies IT (P) Ltd.  
