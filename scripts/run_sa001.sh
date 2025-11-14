#!/bin/bash
# Convenience script to run SA-001 sales data analysis

python -m src.sa001.main \
    --csv data/sample_sales.csv \
    --top-n 5

