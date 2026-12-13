"""STEP 1 - Understand the data
Load the raw dataset and answer: how big is it, what columns does it have,
are there missing or impossible values, and is the target balanced?
Output: reports/data_summary.json
"""
import json

import _setup
from src import config
from src.data_prep import load_raw

_setup.banner(1, "Understand the data")
df = load_raw()

print(f"Rows: {df.shape[0]}   Columns: {df.shape[1]}")
print("\nFirst 5 rows:")
print(df.head().to_string())
print("\nStatistics:")
print(df.describe().round(2).T.to_string())

counts = df[config.TARGET].value_counts().sort_index()
print(f"\nTarget balance: {counts[0]} without diabetes ({counts[0] / len(df):.1%}), "
      f"{counts[1]} with diabetes ({counts[1] / len(df):.1%})")

zeros = {c: int((df[c] == 0).sum()) for c in config.ZERO_MEANS_MISSING}
print("\nImpossible zeros (= value not recorded):")
for col, n in zeros.items():
    print(f"  {col:<15} {n:>4}  ({n / len(df):.1%})")
print(f"Blank cells: {int(df.isna().sum().sum())}   Duplicate rows: {int(df.duplicated().sum())}")

summary = {
    "rows": int(df.shape[0]), "columns": int(df.shape[1]),
    "features": [c for c in df.columns if c != config.TARGET],
    "target_counts": {"no_diabetes": int(counts[0]), "diabetes": int(counts[1])},
    "invalid_zeros": zeros, "blank_cells": int(df.isna().sum().sum()),
    "duplicates": int(df.duplicated().sum()),
    "stats": df.describe().round(2).to_dict(),
}
config.REPORTS_DIR.mkdir(exist_ok=True)
config.DATA_SUMMARY.write_text(json.dumps(summary, indent=2))
print(f"\nSaved: {config.DATA_SUMMARY.relative_to(config.ROOT)}")
