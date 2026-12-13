"""Lets the step scripts import the shared code in src/ (run them from the project folder)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def banner(step, title):
    line = "=" * 64
    print(f"\n{line}\n STEP {step}: {title}\n{line}")
