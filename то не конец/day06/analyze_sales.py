import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def load_sales(path: Path) -> pd.DataFrame:
    sales = pd.read_csv(path, parse_dates=["date"])
    required = {
        "order_id", "customer_id", "date", "region", "category",
        "product", "quantity", "unit_price", "discount", "sales",
    }
    missing = required.difference(sales.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    return sales


def calculate_metrics(sales: pd.DataFrame) -> dict[str, float | int]:
    return {
        "rows": len(sales),
        "unique_orders": sales["order_id"].nunique(),
        "unique_customers": sales["customer_id"].nunique(),
        "total_revenue": float(sales["sales"].sum()),
        "average_order_value": float(
            sales.groupby("order_id", sort=False)["sales"].sum().mean()
        ),
    }


def save_plots(sales: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    monthly = (
        sales.assign(month=sales["date"].dt.to_period("M").astype(str))
        .groupby("month", sort=True)["sales"]
        .sum()
    )

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(monthly.index, monthly.values, marker="o", linewidth=2)
    ax.set_title("Monthly Sales Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_dir / "monthly_revenue.png", dpi=150)
    plt.close(fig)

    region = sales.groupby("region", sort=True)["sales"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(region.index, region.values, color="#4C78A8")
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue")
    fig.tight_layout()
    fig.savefig(output_dir / "regional_revenue.png", dpi=150)
    plt.close(fig)

    category = sales.groupby("category", sort=True)["sales"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(category.index, category.values, color="#F58518")
    ax.set_title("Revenue by Product Category")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("Category")
    fig.tight_layout()
    fig.savefig(output_dir / "category_revenue.png", dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze sales_100k.csv and save three charts."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/sales_100k.csv"),
    )
    parser.add_argument(
        "--plots",
        type=Path,
        default=Path("day06/plots"),
    )
    args = parser.parse_args()

    sales = load_sales(args.input)
    metrics = calculate_metrics(sales)
    save_plots(sales, args.plots)

    print("Sales analysis")
    print(f"Data rows: {metrics['rows']:,}")
    print(f"Unique orders: {metrics['unique_orders']:,}")
    print(f"Unique customers: {metrics['unique_customers']:,}")
    print(f"Total revenue: {metrics['total_revenue']:,.2f}")
    print(f"Average order value: {metrics['average_order_value']:,.2f}")
    print(f"Plots: {args.plots}")


if __name__ == "__main__":
    main()
