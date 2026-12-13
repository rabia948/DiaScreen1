"""Runs steps 1 to 5 in order. Usage (from the project folder):  python pipeline/run_all.py"""
import runpy
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ["step1_understand_data.py", "step2_clean_and_split.py", "step3_visualize_data.py",
         "step4_train_models.py", "step5_evaluate_models.py"]

start = time.time()
for step in STEPS:
    runpy.run_path(str(HERE / step), run_name="__main__")
print(f"\nAll 5 steps finished in {time.time() - start:.0f} s. Start the app with:  streamlit run app.py")
