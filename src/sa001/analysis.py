"""Pure functions for sales data analysis."""

import pandas as pd


def calculate_total_revenue(df: pd.DataFrame) -> float:
    """Calculate total revenue across all orders.

    Args:
        df: DataFrame with sales data (must have 'revenue' column)

    Returns:
        Total revenue as float
    """
    return float(df["revenue"].sum())


def calculate_average_order_value(df: pd.DataFrame) -> float:
    """Calculate average order value.

    Args:
        df: DataFrame with sales data (must have 'revenue' and 'order_id' columns)

    Returns:
        Average order value as float
    """
    total_revenue = df["revenue"].sum()
    unique_orders = df["order_id"].nunique()
    if unique_orders == 0:
        return 0.0
    return float(total_revenue / unique_orders)


def revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by product.

    Args:
        df: DataFrame with sales data (must have 'product' and 'revenue' columns)

    Returns:
        DataFrame with columns: product, revenue (sorted by revenue descending)
    """
    result: pd.DataFrame = df.groupby("product", as_index=False).agg({"revenue": "sum"})
    result = result.sort_values(by="revenue", ascending=False)
    return result


def revenue_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by category.

    Args:
        df: DataFrame with sales data (must have 'category' and 'revenue' columns)

    Returns:
        DataFrame with columns: category, revenue (sorted by revenue descending)
    """
    result: pd.DataFrame = df.groupby("category", as_index=False).agg({"revenue": "sum"})
    result = result.sort_values(by="revenue", ascending=False)
    return result


def revenue_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by month.

    Args:
        df: DataFrame with sales data (must have 'order_date' and 'revenue' columns)

    Returns:
        DataFrame with columns: month, revenue (sorted by month)
    """
    df_copy = df.copy()
    df_copy["month"] = df_copy["order_date"].dt.to_period("M")
    result: pd.DataFrame = df_copy.groupby("month", as_index=False).agg({"revenue": "sum"})
    result["month"] = result["month"].astype(str)
    result = result.sort_values(by="month")
    return result


def revenue_by_quarter(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by quarter.

    Args:
        df: DataFrame with sales data (must have 'order_date' and 'revenue' columns)

    Returns:
        DataFrame with columns: quarter, revenue (sorted by quarter)
    """
    df_copy = df.copy()
    df_copy["quarter"] = df_copy["order_date"].dt.to_period("Q")
    result: pd.DataFrame = df_copy.groupby("quarter", as_index=False).agg({"revenue": "sum"})
    result["quarter"] = result["quarter"].astype(str)
    result = result.sort_values(by="quarter")
    return result


def revenue_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by year.

    Args:
        df: DataFrame with sales data (must have 'order_date' and 'revenue' columns)

    Returns:
        DataFrame with columns: year, revenue (sorted by year)
    """
    df_copy = df.copy()
    df_copy["year"] = df_copy["order_date"].dt.year
    result: pd.DataFrame = df_copy.groupby("year", as_index=False).agg({"revenue": "sum"})
    result = result.sort_values(by="year")
    return result


def top_products_by_revenue(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Get top N products by total revenue.

    Args:
        df: DataFrame with sales data (must have 'product' and 'revenue' columns)
        n: Number of top products to return

    Returns:
        DataFrame with columns: product, revenue (top N products)
    """
    result = revenue_by_product(df)
    return result.head(n)


def top_products_by_quantity(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Get top N products by total quantity sold.

    Args:
        df: DataFrame with sales data (must have 'product' and 'quantity' columns)
        n: Number of top products to return

    Returns:
        DataFrame with columns: product, quantity (top N products)
    """
    result: pd.DataFrame = df.groupby("product", as_index=False).agg({"quantity": "sum"})
    result = result.sort_values(by="quantity", ascending=False)
    return result.head(n)


def revenue_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by region.

    Args:
        df: DataFrame with sales data (must have 'region' and 'revenue' columns)

    Returns:
        DataFrame with columns: region, revenue (sorted by revenue descending)
    """
    result: pd.DataFrame = df.groupby("region", as_index=False).agg({"revenue": "sum"})
    result = result.sort_values(by="revenue", ascending=False)
    return result


def revenue_by_channel(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total revenue grouped by channel.

    Args:
        df: DataFrame with sales data (must have 'channel' and 'revenue' columns)

    Returns:
        DataFrame with columns: channel, revenue (sorted by revenue descending)
    """
    result: pd.DataFrame = df.groupby("channel", as_index=False).agg({"revenue": "sum"})
    result = result.sort_values(by="revenue", ascending=False)
    return result


def product_revenue_contribution(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate percentage contribution of each product to total revenue.

    Args:
        df: DataFrame with sales data (must have 'product' and 'revenue' columns)

    Returns:
        DataFrame with columns: product, revenue, contribution_pct (sorted by revenue descending)
    """
    total_revenue = df["revenue"].sum()
    if total_revenue == 0:
        result = revenue_by_product(df)
        result["contribution_pct"] = 0.0
        return result

    result = revenue_by_product(df)
    result["contribution_pct"] = (result["revenue"] / total_revenue) * 100.0
    return result


def rolling_7day_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate rolling 7-day revenue.

    Args:
        df: DataFrame with sales data (must have 'order_date' and 'revenue' columns)

    Returns:
        DataFrame with columns: date, revenue, rolling_7d_revenue (sorted by date)
    """
    df_copy = df.copy()
    df_copy = df_copy.sort_values(by="order_date")

    # Create date column for grouping
    df_copy["date"] = df_copy["order_date"].dt.date

    # Group by date
    daily_revenue: pd.DataFrame = df_copy.groupby("date", as_index=False).agg({"revenue": "sum"})

    # Convert date back to datetime
    daily_revenue["date"] = pd.to_datetime(daily_revenue["date"])

    # Calculate rolling 7-day sum
    daily_revenue["rolling_7d_revenue"] = (
        daily_revenue["revenue"].rolling(window=7, min_periods=1).sum()
    )

    # Select and rename columns
    result = daily_revenue[["date", "revenue", "rolling_7d_revenue"]].copy()
    result = result.sort_values(by="date")
    return result
