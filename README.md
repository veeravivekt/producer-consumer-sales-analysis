# Build Challenge Repository

This repository contains implementations for two assignments:

- **PC-001**: Classic producer-consumer pattern with thread synchronization, blocking queue, and wait/notify
- **SA-001**: CSV sales data analysis with functional/stream-style aggregations

## Project Structure

![Project Structure](images/project_strucutre.png)

## Requirements

- Python 3.11+
- Dependencies: pandas
- Dev dependencies: pytest, ruff, mypy

## Quickstart

### Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install package and dependencies
pip install -e ".[dev]"
```

Or using `uv`:

```bash
uv venv && uv pip install -e ".[dev]"
```

### Run Tests

```bash
pytest -q
```

### Run PC-001 (Producer-Consumer)

```bash
python -m src.pc001.main --items 50 --queue-capacity 8 --producers 1 --consumers 2
```

Or use the convenience script:

```bash
./scripts/run_pc001.sh
```

### Run SA-001 (Sales Analysis)

```bash
python -m src.sa001.main --csv data/sample_sales.csv --top-n 5
```

Or use the convenience script:

```bash
./scripts/run_sa001.sh
```

## Verification and Outputs

### Test Results

All unit tests for both PC-001 and SA-001 implementations pass successfully.

![Test Results - All Passing](images/test_results_all_passing.png)

#### Test Coverage

Code coverage report showing comprehensive test coverage across all modules.

![Test Coverage Report](images/test_coverage.png)

### Code Quality Checks

#### Linting Results (Ruff)

Code linting using Ruff shows no errors or warnings.

![Linting Results](images/linting_results.png)

#### Type Checking (MyPy)

Type checking using MyPy confirms all type annotations are correct.

![Type Checking Results](images/type_checking.png)

### PC-001: Producer-Consumer Implementation

#### Condition Queue Implementation

Demonstration of the producer-consumer pattern using custom Condition-based queue implementation with explicit wait/notify semantics.

![PC-001 Condition Queue Output](images/pc001_condition_output.png)

#### Standard Queue Implementation

Demonstration of the producer-consumer pattern using Python's built-in `queue.Queue` for comparison.

![PC-001 Standard Queue Output](images/pc001_standard_output.png)

**Key Features Demonstrated:**
- Thread-safe producer-consumer synchronization
- Bounded queue with capacity limits
- Multiple producers and consumers
- Proper item processing and tracking
- Success verification: All items processed correctly

### SA-001: Sales Analysis Implementation

#### Complete Analysis Output

Full sales data analysis output showing all computed metrics and aggregations.

![SA-001 Full Output](images/sa001_full_output.png)

**Analysis Includes:**
- Basic metrics (Total Revenue, Average Order Value, Total Orders, Total Products)
- Revenue by Product
- Revenue by Category
- Revenue by Region
- Revenue by Channel
- Time-based analysis (Monthly, Quarterly, Yearly)
- Rolling 7-day revenue
- Top products by revenue and quantity
- Product revenue contribution percentages

## Design Decisions

### PC-001: Condition vs queue.Queue

**ConditionQueue Implementation:**
- Demonstrates classic producer-consumer synchronization using `Condition` variables
- Explicit wait/notify semantics for educational purposes
- Custom bounded buffer using `deque` with capacity limit
- Full control over synchronization logic

**StandardQueue Implementation:**
- Uses Python's built-in `queue.Queue` for comparison
- Production-ready, battle-tested implementation
- Simpler code, less control over internals

Both implementations produce identical results, demonstrating that the abstraction works correctly regardless of the underlying mechanism.

### SA-001: Functional Style

- **Pure Functions**: All analysis functions are pure (no side effects), making them:
  - Easy to test with in-memory DataFrames
  - Composable and reusable
  - Deterministic and predictable

- **Separation of Concerns**:
  - `dataset.py`: Data loading and validation
  - `analysis.py`: Pure analysis functions
  - `queries.py`: Orchestration and formatting
  - `main.py`: CLI interface

- **Pandas GroupBy**: Leverages pandas' efficient groupby operations for aggregations, providing high performance on large datasets with clean, readable code.

## Extending the Code

### Adding New SA-001 Analyses

1. **New Analysis Function**: Add a pure function in `analysis.py`:
   ```python
   def new_analysis(df: pd.DataFrame) -> pd.DataFrame:
       """Your new analysis."""
       result = df.groupby(...).agg(...)
       return result
   ```

2. **Add to Queries**: Import and call in `queries.py`:
   ```python
   from src.sa001.analysis import new_analysis
   
   def run_all_analyses(df: pd.DataFrame, top_n: int = 10) -> None:
       ...
       result = new_analysis(df)
       print_table(result, "New Analysis")
   ```

### Changing Dataset Path

Update the CSV path in:
- `scripts/run_sa001.sh`
- Or pass `--csv` argument directly when running
