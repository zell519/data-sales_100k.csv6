import argparse
from pathlib import Path

import numpy as np
import pandas as pd


DEFAULT_SEED = 20240517
DEFAULT_ROWS = 100_000


def generate_sales(output: Path, rows: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    regions = np.array(["North", "South", "East", "West", "Central"])
    categories = np.array(["Electronics", "Furniture", "Clothing", "Food", "Office"])
    products = {
        "Electronics": ["Laptop", "Phone", "Headphones", "Tablet"],
        "Furniture": ["Desk", "Chair", "Shelf", "Sofa"],
        "Clothing": ["Jacket", "Shoes", "Shirt", "Jeans"],
        "Food": ["Coffee", "Chocolate", "Tea", "Snack"],
        "Office": ["Notebook", "Printer", "Pen", "Monitor"],
    }

    category = rng.choice(categories, size=rows)
    region = rng.choice(regions, size=rows)
    product = np.array([
        rng.choice(products[name])
        for name in category
    ])
    quantity = rng.integers(1, 8, size=rows)
    unit_price = rng.lognormal(mean=4.2, sigma=0.75, size=rows).round(2)
    discount = rng.choice(
        np.array([0.0, 0.05, 0.10, 0.15, 0.20]),
        size=rows,
        p=np.array([0.45, 0.20, 0.18, 0.12, 0.05]),
    )

    # A range of two years makes monthly trends and date filtering useful.
    start = pd.Timestamp("2024-01-01")
    end = pd.Timestamp("2025-12-31")
    day_offsets = rng.integers(0, (end - start).days + 1, size=rows)
    date = start + pd.to_timedelta(day_offsets, unit="D")

    # Repeated order IDs make line items possible: the CSV has 100,000 rows,
    # but fewer unique orders.
    order_count = int(rows * 0.75)
    order_id_numbers = rng.integers(1, order_count + 1, size=rows)

    customer_count = 18_000
    customer_id = rng.integers(1, customer_count + 1, size=rows)

    gross_sales = quantity * unit_price
    net_sales = (gross_sales * (1 - discount)).round(2)

    sales = pd.DataFrame({
        "order_id": [f"ORD-{number:07d}" for number in order_id_numbers],
        "customer_id": [f"CUST-{number:05d}" for number in customer_id],
        "date": date.strftime("%Y-%m-%d"),
        "region": region,
        "category": category,
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "sales": net_sales,
    })

    output.parent.mkdir(parents=True, exist_ok=True)
    sales.to_csv(output, index=False)
    return sales


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a reproducible 100,000-row sales dataset."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/sales_100k.csv"),
        help="CSV output path",
    )
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()

    if args.rows < 1:
        parser.error("--rows must be positive")

    sales = generate_sales(args.output, args.rows, args.seed)
    print(f"Generated {len(sales):,} rows")
    print(f"Unique orders: {sales['order_id'].nunique():,}")
    print(f"CSV: {args.output}")


if __name__ == "__main__":
    main()
