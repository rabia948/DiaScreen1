"""STEP 2 - Clean and split the data
1. Replace impossible zeros with NaN (missing).
2. Split into a training set (80 %) and a test set (20 %), keeping the same share of
   diabetes cases in both (stratified).
Missing values are filled later, inside the model pipeline, using medians learned from the
training set only - so no information leaks from the test set.
Output: data/processed/diabetes_clean.csv, train.csv, test.csv, reports/cleaning_report.json
"""
import json

import _setup
from src import config
from src.data_prep import load_raw, replace_invalid_zeros, split

_setup.banner(2, "Clean and split the data")
raw = load_raw()
clean = replace_invalid_zeros(raw)

missing = {c: int(clean[c].isna().sum()) for c in config.ZERO_MEANS_MISSING}
print("Zeros replaced with NaN:")
for col, n in missing.items():
    print(f"  {col:<15} {n:>4}")
print(f"  {'Total':<15} {sum(missing.values()):>4}")

train, test = split(clean)
print(f"\nTraining set: {len(train)} rows   ({train[config.TARGET].mean():.1%} diabetes)")
print(f"Test set:     {len(test)} rows   ({test[config.TARGET].mean():.1%} diabetes)")

config.CLEAN_DATA.parent.mkdir(parents=True, exist_ok=True)
clean.to_csv(config.CLEAN_DATA, index=False)
train.to_csv(config.TRAIN_DATA, index=False)
test.to_csv(config.TEST_DATA, index=False)

report = {
    "raw_rows": len(raw), "missing_after_cleaning": missing,
    "total_missing": sum(missing.values()),
    "train_rows": len(train), "test_rows": len(test),
    "train_diabetes_rate": round(float(train[config.TARGET].mean()), 4),
    "test_diabetes_rate": round(float(test[config.TARGET].mean()), 4),
    "train_medians": {c: float(train[c].median()) for c in config.FEATURES_DETAILED},
}
config.CLEANING_REPORT.write_text(json.dumps(report, indent=2))
for p in [config.CLEAN_DATA, config.TRAIN_DATA, config.TEST_DATA, config.CLEANING_REPORT]:
    print(f"Saved: {p.relative_to(config.ROOT)}")
