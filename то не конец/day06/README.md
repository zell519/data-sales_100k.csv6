# Day 6 - Analysis of 100,000 Sales

This project generates and analyzes a reproducible dataset containing exactly 100,000 sale-line rows. The CSV is not required to be committed; it can be recreated with one command.

## Run

From the repository root:

```powershell
python day06/generate_sales.py --output data/sales_100k.csv
python day06/analyze_sales.py --input data/sales_100k.csv --plots day06/plots
streamlit run day06/dashboard.py
```

Install dependencies once:

```powershell
python -m pip install -r day06/requirements.txt
```

## Reproducibility

- Seed: `20240517`
- Default row count: `100,000`
- Output: `data/sales_100k.csv`
- The generator uses NumPy's `default_rng`, so the seed and row count fully define the generated data.

To regenerate exactly the same default dataset:

```powershell
python day06/generate_sales.py --seed 20240517 --rows 100000
```

## Rows vs. orders

A row represents one sale line (a product line in an order). An order can contain several sale lines, so the number of rows is not the number of orders. In the default dataset, 100,000 rows contain 55,215 unique orders.

## Key numeric results

The verified results below are from the default generated dataset:

1. The dataset contains **100,000 sale-line rows** and **55,215 unique order IDs**.
2. Total net revenue is **33,406,282.76**.
3. Average revenue per unique order is **605.02**.
