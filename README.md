# BrightCart – Retail Data Engineering Project

## Project Overview

BrightCart is a fictional retail company. This project focuses on building an end-to-end retail data platform using Python, PostgreSQL, SQL, data modelling, and Power BI.

The platform processes retail data through different layers, performs data cleaning and validation, stores structured data in a dimensional model, and presents business insights through an interactive Power BI dashboard.

## Project Objectives

- Generate realistic retail datasets using Python.
- Ingest raw data into PostgreSQL.
- Perform data quality checks using SQL.
- Clean and transform data using Python and Pandas.
- Organise data into Bronze, Silver, and Gold layers.
- Design a Star Schema for analytical reporting.
- Build fact and dimension tables.
- Create an interactive Power BI dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data generation, ingestion, and cleaning |
| Pandas | Data manipulation and transformation |
| NumPy | Numerical operations |
| PostgreSQL | Relational database and data storage |
| SQL | Data validation, transformation, and modelling |
| Power BI | Data visualisation and reporting |
| Git | Version control |
| GitHub | Project hosting and collaboration |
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
│   ├── dim_date.sql
│   ├── dimensional_model.sql
│   ├── gold_schema.sql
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

## Dataset Description

The project uses the following retail datasets:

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
- Used reproducible data generation.

### 2. Data Ingestion

- Loaded raw CSV files into PostgreSQL.
- Created staging tables.
- Used Python for data ingestion.
- Loaded approximately one million sales detail records.

### 3. Data Quality Checks

Performed SQL-based data validation to identify:

- Missing values.
- Duplicate records.
- Invalid data.
- Incorrect data types.
- Referential integrity issues.

### 4. Data Cleaning and Transformation

- Used Python and Pandas for data cleaning.
- Handled missing and invalid values.
- Applied data type conversions.
- Separated invalid records into a quarantine layer.
- Stored cleaned data in the Silver layer.

### 5. Data Modelling

Designed a Star Schema for analytical reporting.

The Gold layer contains the following tables:

**Dimension Tables**
- `gold.dim_customers`
- `gold.dim_products`
- `gold.dim_stores`
- `gold.dim_date`

**Fact Table**
- `gold.fact_sales`

The fact table connects to the dimension tables using their respective keys.

This structure supports efficient analytical queries and Power BI reporting.

### 6. Power BI Dashboard

Connected Power BI to PostgreSQL and imported the Gold layer tables.

Created an interactive retail sales dashboard with the following KPIs and visualisations:

**Key Performance Indicators**
- Total Customers
- Total Products
- Total Sales
- Total Quantity Sold
- Total Revenue

**Dashboard Visualisations**
- Monthly Revenue Trend
- Top 10 Best-Selling Products
- Revenue by Region
- Revenue by Product Category

### Data Quality Validation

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
- These differences were documented for further investigation.
- No records were modified simply to force the results to match the manifest.


### Pipeline Idempotency Testing

The pipeline was executed twice consecutively to verify idempotency.

Both executions completed successfully.

- Run 1 – Audit Run ID: 14
- Run 2 – Audit Run ID: 15
- Records processed: 0
- Records inserted: 0
- Records updated: 0

Gold table row counts remained unchanged after both executions.

**Result:** Idempotency test passed. No unexpected row-count changes or duplicate records were introduced during repeated executions.

## Dashboard Results

The following results were obtained from the Gold layer:

| KPI | Result |
|---|---:|
| Total Customers | 50,000 |
| Total Products | 1,000 |
| Total Sales | 985,740 |
| Total Quantity Sold | 2,960,407 |
| Total Revenue | 70,968,982,159.75 |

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

- Generate retail datasets using the Python data generation script.
- Create the PostgreSQL database and staging tables.
- Run the ingestion script to load the datasets.
- Execute SQL scripts for data validation and analysis.
- Run the cleaning and transformation process.
- Create the Gold layer and load dimension and fact tables.
- Connect Power BI to PostgreSQL.
- Build and explore the retail sales dashboard.

## Project Outcomes

- Developed an end-to-end retail data engineering workflow.
- Generated and processed large retail datasets.
- Performed data ingestion, cleaning, and validation.
- Implemented Bronze, Silver, and Gold data layers.
- Designed and implemented a Star Schema.
- Created fact and dimension tables in PostgreSQL.
- Developed an interactive Power BI dashboard.
- Used Git and GitHub for project version control.

## Conclusion

This project provided practical experience in data engineering concepts, including data generation, ingestion, cleaning, transformation, relational database management, dimensional modelling, and business intelligence.

The completed platform transforms raw retail data into structured analytical data that can be used to understand sales performance and support business decision-making.

---

**Project:** BrightCart – Retail Data Engineering Project  
**Repository:** [GitHub – Retail Data Engineering](https://github.com/Annmariyajoby/retail_data_engineering)
