# BrightCart – Data Quality Report

## 1. Overview

This report describes the data quality validation and cleaning process performed in the BrightCart Retail Data Engineering Platform.

The objective is to identify duplicate, missing, and invalid records and prepare reliable datasets for analytics.

## 2. Data Quality Checks

The following checks were performed:

- Duplicate record detection.
- Missing value identification.
- Invalid record validation.
- Data type validation.
- Data consistency checks.
- Record quarantine management.

## 3. Cleaning Results

The following results were recorded during the data cleaning process.

| Dataset | Records After Cleaning | Quarantined Records |
|---|---:|---:|
| Customers | 50,000 | 500 |
| Products | 997 | 3 |
| Stores | 25 | 0 |
| Orders | 396,206 | 3,794 |
| Sales Details | 985,740 | 19,260 |

## 4. Data Quality Summary

### Customers
- 50,000 records retained.
- 500 records quarantined.

### Products
- 997 records retained.
- 3 records quarantined.

### Stores
- 25 records retained.
- No records quarantined.

### Orders
- 396,206 records retained.
- 3,794 records quarantined.

### Sales Details
- 985,740 records retained.
- 19,260 records quarantined.

## 5. Bronze and Silver Layers

### Bronze
Raw source data is preserved without modifying the original records.

### Silver
Data is cleaned, validated, deduplicated, and stored in Parquet format.

Rejected records are stored in the quarantine folder with rejection reasons.

## 6. Quarantine Management

Invalid and rejected records are separated from the cleaned datasets.

The quarantine layer helps maintain data reliability and supports further investigation of rejected records.

## 7. Conclusion

The BrightCart data quality process improves the reliability and consistency of retail datasets.

The cleaned Silver datasets provide a foundation for dimensional modelling, Gold-layer processing, and Power BI analytics.