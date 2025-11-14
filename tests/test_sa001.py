"""Unit tests for SA-001 sales data analysis functions."""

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


def create_sample_dataframe() -> pd.DataFrame:
    """Create a sample DataFrame for testing."""
    data = {
        "order_id": ["ORD001", "ORD002", "ORD003", "ORD004", "ORD005"],
        "order_date": pd.to_datetime(
            ["2024-01-15", "2024-01-16", "2024-02-01", "2024-02-15", "2024-03-01"]
        ),
        "product": ["Laptop", "Mouse", "Laptop", "Keyboard", "Mouse"],
        "category": ["Electronics", "Electronics", "Electronics", "Electronics", "Electronics"],
        "unit_price": [1000.0, 25.0, 1000.0, 75.0, 25.0],
        "quantity": [1, 2, 1, 1, 3],
        "region": ["NA", "EU", "NA", "EU", "ASIA"],
        "channel": ["Online", "Retail", "Online", "Online", "Retail"],
    }
    df = pd.DataFrame(data)
    df["revenue"] = df["unit_price"] * df["quantity"]
    return df


class TestBasicMetrics:
    """Tests for basic revenue metrics."""

    def test_calculate_total_revenue(self) -> None:
        """Test total revenue calculation."""
        df = create_sample_dataframe()
        total = calculate_total_revenue(df)
        expected = 1000.0 + 50.0 + 1000.0 + 75.0 + 75.0  # 2200.0
        assert total == expected

    def test_calculate_total_revenue_empty(self) -> None:
        """Test total revenue with empty DataFrame."""
        df = pd.DataFrame({"revenue": []})
        total = calculate_total_revenue(df)
        assert total == 0.0

    def test_calculate_average_order_value(self) -> None:
        """Test average order value calculation."""
        df = create_sample_dataframe()
        avg = calculate_average_order_value(df)
        # 5 unique orders, total revenue 2200.0
        expected = 2200.0 / 5
        assert avg == expected

    def test_calculate_average_order_value_empty(self) -> None:
        """Test average order value with empty DataFrame."""
        df = pd.DataFrame({"revenue": [], "order_id": []})
        avg = calculate_average_order_value(df)
        assert avg == 0.0


class TestGroupByAnalyses:
    """Tests for groupby-based analyses."""

    def test_revenue_by_product(self) -> None:
        """Test revenue by product grouping."""
        df = create_sample_dataframe()
        result = revenue_by_product(df)

        assert len(result) == 3
        assert "product" in result.columns
        assert "revenue" in result.columns

        laptop_revenue = result[result["product"] == "Laptop"]["revenue"].iloc[0]
        assert laptop_revenue == 2000.0

        mouse_revenue = result[result["product"] == "Mouse"]["revenue"].iloc[0]
        assert mouse_revenue == 125.0

    def test_revenue_by_category(self) -> None:
        """Test revenue by category grouping."""
        df = create_sample_dataframe()
        result = revenue_by_category(df)

        assert len(result) == 1
        assert result.iloc[0]["category"] == "Electronics"
        assert result.iloc[0]["revenue"] == 2200.0

    def test_revenue_by_region(self) -> None:
        """Test revenue by region grouping."""
        df = create_sample_dataframe()
        result = revenue_by_region(df)

        assert len(result) == 3
        na_revenue = result[result["region"] == "NA"]["revenue"].iloc[0]
        assert na_revenue == 2000.0

    def test_revenue_by_channel(self) -> None:
        """Test revenue by channel grouping."""
        df = create_sample_dataframe()
        result = revenue_by_channel(df)

        assert len(result) == 2
        online_revenue = result[result["channel"] == "Online"]["revenue"].iloc[0]
        assert online_revenue == 2075.0


class TestTimeBasedAnalyses:
    """Tests for time-based analyses."""

    def test_revenue_by_month(self) -> None:
        """Test revenue by month grouping."""
        df = create_sample_dataframe()
        result = revenue_by_month(df)

        assert "month" in result.columns
        assert "revenue" in result.columns
        assert len(result) == 3  # Jan, Feb, Mar

    def test_revenue_by_quarter(self) -> None:
        """Test revenue by quarter grouping."""
        df = create_sample_dataframe()
        result = revenue_by_quarter(df)

        assert "quarter" in result.columns
        assert "revenue" in result.columns
        assert len(result) == 1  # All in Q1 2024

    def test_revenue_by_year(self) -> None:
        """Test revenue by year grouping."""
        df = create_sample_dataframe()
        result = revenue_by_year(df)

        assert "year" in result.columns
        assert "revenue" in result.columns
        assert result.iloc[0]["year"] == 2024


class TestTopNAnalyses:
    """Tests for top-N analyses."""

    def test_top_products_by_revenue(self) -> None:
        """Test top products by revenue."""
        df = create_sample_dataframe()
        result = top_products_by_revenue(df, n=2)

        assert len(result) == 2
        assert result.iloc[0]["product"] == "Laptop"
        assert result.iloc[0]["revenue"] == 2000.0

    def test_top_products_by_quantity(self) -> None:
        """Test top products by quantity."""
        df = create_sample_dataframe()
        result = top_products_by_quantity(df, n=2)

        assert len(result) == 2
        assert result.iloc[0]["product"] == "Mouse"
        assert result.iloc[0]["quantity"] == 5

    def test_top_products_n_larger_than_data(self) -> None:
        """Test top products when n is larger than available products."""
        df = create_sample_dataframe()
        result = top_products_by_revenue(df, n=100)

        assert len(result) == 3  # Only 3 unique products


class TestAdditionalAnalyses:
    """Tests for additional analysis functions."""

    def test_product_revenue_contribution(self) -> None:
        """Test product revenue contribution percentage."""
        df = create_sample_dataframe()
        result = product_revenue_contribution(df)

        assert "product" in result.columns
        assert "revenue" in result.columns
        assert "contribution_pct" in result.columns

        total_pct = result["contribution_pct"].sum()
        assert abs(total_pct - 100.0) < 0.01  # Should sum to ~100%

    def test_rolling_7day_revenue(self) -> None:
        """Test rolling 7-day revenue calculation."""
        df = create_sample_dataframe()
        result = rolling_7day_revenue(df)

        assert "date" in result.columns
        assert "revenue" in result.columns
        assert "rolling_7d_revenue" in result.columns
        assert len(result) > 0

        # Rolling sum should be >= daily revenue
        for _, row in result.iterrows():
            assert row["rolling_7d_revenue"] >= row["revenue"]


class TestEdgeCases:
    """Tests for edge cases."""

    def test_empty_dataframe(self) -> None:
        """Test functions handle empty DataFrame."""
        df = pd.DataFrame(
            columns=[
                "order_id",
                "order_date",
                "product",
                "category",
                "unit_price",
                "quantity",
                "region",
                "channel",
                "revenue",
            ]
        )

        assert calculate_total_revenue(df) == 0.0
        assert calculate_average_order_value(df) == 0.0
        assert len(revenue_by_product(df)) == 0
        assert len(revenue_by_category(df)) == 0

    def test_null_values(self) -> None:
        """Test functions handle null values."""
        data = {
            "order_id": ["ORD001", "ORD002"],
            "order_date": pd.to_datetime(["2024-01-15", None]),
            "product": ["Laptop", None],
            "category": ["Electronics", "Electronics"],
            "unit_price": [1000.0, None],
            "quantity": [1, 2],
            "region": ["NA", "EU"],
            "channel": ["Online", "Retail"],
        }
        df = pd.DataFrame(data)
        df["revenue"] = df["unit_price"] * df["quantity"]

        # Should not crash, but may have NaN results
        total = calculate_total_revenue(df)
        assert pd.notna(total) or total == 0.0

    def test_zero_revenue(self) -> None:
        """Test functions handle zero revenue."""
        data = {
            "order_id": ["ORD001"],
            "order_date": pd.to_datetime(["2024-01-15"]),
            "product": ["Laptop"],
            "category": ["Electronics"],
            "unit_price": [0.0],
            "quantity": [1],
            "region": ["NA"],
            "channel": ["Online"],
        }
        df = pd.DataFrame(data)
        df["revenue"] = df["unit_price"] * df["quantity"]

        assert calculate_total_revenue(df) == 0.0
        result = product_revenue_contribution(df)
        assert len(result) == 1

    def test_single_row(self) -> None:
        """Test functions handle single row DataFrame."""
        data = {
            "order_id": ["ORD001"],
            "order_date": pd.to_datetime(["2024-01-15"]),
            "product": ["Laptop"],
            "category": ["Electronics"],
            "unit_price": [1000.0],
            "quantity": [1],
            "region": ["NA"],
            "channel": ["Online"],
        }
        df = pd.DataFrame(data)
        df["revenue"] = df["unit_price"] * df["quantity"]

        assert calculate_total_revenue(df) == 1000.0
        assert calculate_average_order_value(df) == 1000.0
        assert len(revenue_by_product(df)) == 1
        assert len(revenue_by_category(df)) == 1
