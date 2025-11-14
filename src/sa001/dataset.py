"""CSV loading utilities for sales data."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

# Expected columns in the sales CSV
EXPECTED_COLUMNS = [
    "order_id",
    "order_date",
    "product",
    "category",
    "unit_price",
    "quantity",
    "region",
    "channel",
]


def load_sales_data(csv_path: str | Path) -> pd.DataFrame:
    """Load sales data from a CSV file.

    Args:
        csv_path: Path to the CSV file

    Returns:
        DataFrame with sales data

    Raises:
        FileNotFoundError: If the CSV file doesn't exist
        ValueError: If the CSV doesn't have the expected columns
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    logger.info("Loading sales data from %s", csv_path)

    # Load CSV
    df = pd.read_csv(csv_path)

    # Validate columns
    missing_cols = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing_cols:
        raise ValueError(
            f"CSV is missing required columns: {missing_cols}. Expected columns: {EXPECTED_COLUMNS}"
        )

    # Parse order_date as datetime
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    # Ensure numeric columns are numeric
    numeric_cols = ["unit_price", "quantity"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Calculate revenue
    df["revenue"] = df["unit_price"] * df["quantity"]

    logger.info("Loaded %d rows", len(df))
    logger.info("Date range: %s to %s", df["order_date"].min(), df["order_date"].max())

    return df
