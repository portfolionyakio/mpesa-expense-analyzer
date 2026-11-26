# M-Pesa & Expense SMS Analyzer

A lightweight Python data-parsing tool that extracts structured financial records from raw mobile money (M-Pesa) SMS confirmations, categorizes expenses, and exports a clean CSV dataset for further analysis.

## Features
- **Regex Text Extraction:** Parses transaction IDs, dates, timestamps, recipients, amounts, and transaction fees from unstructured SMS text.
- **Automated Categorization:** Groups expenses into Utilities, Groceries, Transport, and Personal Transfers.
- **CSV Export:** Outputs a clean `cleaned_expenses.csv` file ready for Power BI, Excel, or Pandas analysis.

## How to Run
```bash
python analyzer.py
```
