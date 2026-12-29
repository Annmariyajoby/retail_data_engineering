# BrightCart – Data Quality Report

## 1. Project Overview

**Project Name:** BrightCart – Retail Data Engineering Platform  
**Database:** PostgreSQL 16  
**Tools:** Python, Pandas, NumPy, PostgreSQL, PyArrow and SQL  
**Architecture:** Medallion Architecture (Bronze, Silver and Gold)

### Objective

The objective of data quality validation is to identify and handle duplicate, missing, invalid and inconsistent records before loading data into the Gold layer.

The project uses Python and Pandas to clean and validate retail datasets and separates rejected records into a quarantine layer.

---

## 2. Data Quality Validation

The following datasets were generated and processed:

1. Customers
2. Products
3. Stores
4. Orders
5. Sales Details

The validation process included:

- Duplicate record identification.
- Missing value validation.
- Invalid record identification.
- Data consistency checks.
- Record count reconciliation.
- Quarantine of rejected records.

---

## 3. Data Cleaning Summary

The following table shows the actual results after data cleaning.

| Dataset | Generated Records | Cleaned Records | Quarantined Records |
|---|---:|---:|---:|
| Customers | 50,500 | 50,000 | 500 |
| Products | 1,000 | 997 | 3 |
| Stores | 25 | 25 | 0 |
| Orders | 400,000 | 396,206 | 3,794 |
| Sales Details | 1,000,000 | 985,740 | 19,260 |
| **Total** | **1,451,525** | **1,432,968** | **23,557** |

All generated records are accounted for in the cleaned or quarantined datasets.

---

## 4. Data Quality Checks

### 4.1 Duplicate Records

Duplicate records were identified during the cleaning process.

Duplicate records were removed to maintain data consistency and prevent incorrect analytical results.

### 4.2 Missing Values

Missing values were checked during data validation.

Records that failed the applicable validation rules were handled during cleaning or moved to quarantine.

### 4.3 Invalid Records

Invalid records were identified using validation rules.

Examples of validation areas include:

- Invalid customer information.
- Invalid product information.
- Invalid order references.
- Invalid sales details.
- Inconsistent or missing required values.

Records that failed validation were separated into the quarantine layer.

### 4.4 Referential Integrity

Relationships between customers, orders, products, stores and sales details were checked to support consistent data loading.

### 4.5 Record Count Reconciliation

Generated records were compared against cleaned and quarantined records.

The reconciliation formula:

Generated Records = Cleaned Records + Quarantined Records

The record counts reconcile successfully for all five datasets.

---

## 5. Quarantine Management

Rejected records were stored separately in the quarantine folder.

**Location:**

`data/quarantine/`

The quarantine layer helps preserve rejected records for further investigation without loading them into the cleaned dataset.

| Dataset | Quarantined Records |
|---|---:|
| Customers | 500 |
| Products | 3 |
| Stores | 0 |
| Orders | 3,794 |
| Sales Details | 19,260 |
| **Total** | **23,557** |

---

## 6. Medallion Architecture

The project follows a three-layer data architecture.

### Bronze Layer

- Stores raw source data.
- Preserves the original ingested records.
- Maintains ingestion metadata.

### Silver Layer

- Performs data cleaning and transformation.
- Removes duplicate records.
- Validates records.
- Stores cleaned datasets in Parquet format.
- Separates rejected records into quarantine.

### Gold Layer

- Contains analytics-ready dimensional tables.
- Includes fact and dimension tables.
- Supports business reporting and Power BI dashboards.

---

## 7. Final Gold Layer Results

The final Gold layer contains the following records:

| Gold Table | Records |
|---|---:|
| dim_customers | 50,800 |
| dim_products | 1,000 |
| dim_stores | 25 |
| dim_date | 1,461 |
| fact_sales | 985,740 |

**Note:** The 50,800 customer dimension records include historical customer versions created through SCD Type 2. The number of distinct business customers is 50,000.

---

## 8. Data Quality Results

The data cleaning and validation process successfully:

- Identified rejected records.
- Removed invalid and duplicate records according to cleaning rules.
- Preserved rejected records in quarantine.
- Reconciled generated, cleaned and quarantined record counts.
- Prepared cleaned datasets for the Gold layer.
- Supported reliable analytical reporting.

---

## 9. Conclusion

The BrightCart Retail Data Engineering Platform implements data quality validation as part of its ETL pipeline.

The Bronze, Silver and Gold architecture ensures that raw data is preserved, cleaned data is validated, and analytics-ready data is made available for reporting.

The final Gold layer contains 985,740 sales fact records, 50,000 distinct business customers and 1,000 products.

The data quality process improves data consistency, reliability and accuracy for downstream analytics and Power BI reporting.

**Project Status: Data Cleaning and Quality Validation Completed.**