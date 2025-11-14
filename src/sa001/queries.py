"""Query orchestration and tabular output formatting."""

import logging

import pandas as pd

from src.sa001.analysis import (
    calculate_average_order_value,
    calculate_total_revenue,
    product_revenue_contribution,
    revenue_by_category,
    revenue_by_channel,
    revenue_by_month,
    revenue_by_product,
    revenue_by_quarter,
    revenue_by_region,
    revenue_by_year,
    rolling_7day_revenue,
    top_products_by_quantity,
    top_products_by_revenue,
)

logger = logging.getLogger(__name__)


def print_section(title: str) -> None:
    """Print a formatted section title.

    Args:
        title: Section title to print
    """
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_table(df: pd.DataFrame, title: str | None = None) -> None:
    """Print a DataFrame as a formatted table.

    Args:
        df: DataFrame to print
        title: Optional title for the table
    """
    if title:
        print(f"\n{title}:")
        print("-" * 70)

    if df.empty:
        print("(No data)")
        return

    # Format numeric columns for better readability
    df_formatted = df.copy()
    for col in df_formatted.columns:
        if df_formatted[col].dtype in ["float64", "float32"]:
            df_formatted[col] = df_formatted[col].apply(
                lambda x: f"{x:,.2f}" if pd.notna(x) else "N/A"
            )
        elif df_formatted[col].dtype in ["int64", "int32"]:
            df_formatted[col] = df_formatted[col].apply(
                lambda x: f"{x:,}" if pd.notna(x) else "N/A"
            )

    print(df_formatted.to_string(index=False))
    print()


def run_all_analyses(df: pd.DataFrame, top_n: int = 10) -> None:
    """Run all analyses and print results to console.

    Args:
        df: DataFrame with sales data
        top_n: Number of top products to show
    """
    print_section("Sales Data Analysis Results")

    # Basic metrics
    print_section("Basic Metrics")
    total_revenue = calculate_total_revenue(df)
    avg_order_value = calculate_average_order_value(df)
    print(f"Total Revenue: ${total_revenue:,.2f}")
    print(f"Average Order Value: ${avg_order_value:,.2f}")
    print(f"Total Orders: {df['order_id'].nunique():,}")
    print(f"Total Products: {df['product'].nunique():,}")

    # Revenue by product
    print_section("Revenue by Product")
    product_revenue = revenue_by_product(df)
    print_table(product_revenue, "Total Revenue by Product")

    # Revenue by category
    print_section("Revenue by Category")
    category_revenue = revenue_by_category(df)
    print_table(category_revenue, "Total Revenue by Category")

    # Revenue by time period
    print_section("Revenue by Time Period")
    monthly_revenue = revenue_by_month(df)
    print_table(monthly_revenue, "Revenue by Month")

    quarterly_revenue = revenue_by_quarter(df)
    print_table(quarterly_revenue, "Revenue by Quarter")

    yearly_revenue = revenue_by_year(df)
    print_table(yearly_revenue, "Revenue by Year")

    # Top products
    print_section(f"Top {top_n} Products")
    top_by_revenue = top_products_by_revenue(df, n=top_n)
    print_table(top_by_revenue, f"Top {top_n} Products by Revenue")

    top_by_quantity = top_products_by_quantity(df, n=top_n)
    print_table(top_by_quantity, f"Top {top_n} Products by Quantity")

    # Revenue by region and channel
    print_section("Revenue by Region and Channel")
    region_revenue = revenue_by_region(df)
    print_table(region_revenue, "Revenue by Region")

    channel_revenue = revenue_by_channel(df)
    print_table(channel_revenue, "Revenue by Channel")

    # Additional analyses
    print_section("Additional Analyses")
    contribution = product_revenue_contribution(df)
    print_table(contribution.head(top_n), f"Top {top_n} Products by Revenue Contribution (%)")

    rolling_revenue = rolling_7day_revenue(df)
    print_table(rolling_revenue.tail(30), "Rolling 7-Day Revenue (Last 30 Days)")

    print_section("Analysis Complete")
