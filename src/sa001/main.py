"""CLI entrypoint for SA-001 sales data analysis."""

import argparse
import logging
import sys
from pathlib import Path

from src.sa001.dataset import load_sales_data
from src.sa001.queries import run_all_analyses

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Configure logging with INFO level."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def cli() -> None:
    """Command-line interface entry point."""
    parser = argparse.ArgumentParser(
        description="SA-001: CSV sales data analysis with functional/stream-style aggregations"
    )
    parser.add_argument(
        "--csv",
        type=str,
        required=True,
        help="Path to the sales CSV file",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=5,
        help="Number of top products to display (default: 5)",
    )

    args = parser.parse_args()

    # Validate arguments
    if args.top_n <= 0:
        parser.error("--top-n must be positive")

    setup_logging()

    try:
        # Load data
        csv_path = Path(args.csv)
        df = load_sales_data(csv_path)

        # Run analyses
        run_all_analyses(df, top_n=args.top_n)

    except FileNotFoundError as e:
        logger.error("File not found: %s", e)
        sys.exit(1)
    except ValueError as e:
        logger.error("Invalid data: %s", e)
        sys.exit(1)
    except Exception as e:
        logger.error("Error: %s", e, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
