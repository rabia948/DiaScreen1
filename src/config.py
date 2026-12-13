"""Central settings: folder paths, feature lists and risk thresholds.

Every other file imports from here, so a path or a feature list
only has to be changed in one place.
"""
from pathlib import Path

# ---------------------------------------------------------------- folders
ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data"
RAW_DATA = DATA_DIR / "raw" / "diabetes.csv"                 # original file, never edited
CLEAN_DATA = DATA_DIR / "processed" / "diabetes_clean.csv"   # step 2 output
TRAIN_DATA = DATA_DIR / "processed" / "train.csv"            # step 2 output (80 %)
TEST_DATA = DATA_DIR / "processed" / "test.csv"              # step 2 output (20 %)
BATCH_TEMPLATE = DATA_DIR / "templates" / "batch_template.csv"

MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
EDA_FIG_DIR = REPORTS_DIR / "figures" / "eda"
EVAL_FIG_DIR = REPORTS_DIR / "figures" / "evaluation"
DATA_SUMMARY = REPORTS_DIR / "data_summary.json"      # step 1 output
CLEANING_REPORT = REPORTS_DIR / "cleaning_report.json"  # step 2 output
TRAINING_RESULTS = REPORTS_DIR / "training_results.json"  # step 4 output
EVALUATION = REPORTS_DIR / "evaluation.json"          # step 5 output

DB_PATH = ROOT / "database" / "diascreen.db"
LOGO = ROOT / "assets" / "logo.png"

# ---------------------------------------------------------------- dataset
TARGET = "Outcome"

# Detailed model: all 8 measurements (needs a lab report)
FEATURES_DETAILED = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
                     "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]

# Quick screening model: only things a person knows without a blood test
FEATURES_SCREENING = ["Age", "BMI", "BloodPressure", "Pregnancies", "DiabetesPedigreeFunction"]

# In this dataset a value of 0 in these columns means "not measured"
ZERO_MEANS_MISSING = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]

TEST_SIZE = 0.20
RANDOM_STATE = 42
CV_FOLDS = 5

# Data dictionary shown in the app and used in the data card
COLUMNS = {
    "Pregnancies": ("Number of times pregnant", "count", "0 – 17"),
    "Glucose": ("Plasma glucose, 2 hours after an oral glucose test", "mg/dL", "44 – 199"),
    "BloodPressure": ("Diastolic blood pressure (lower number)", "mm Hg", "24 – 122"),
    "SkinThickness": ("Triceps skin-fold thickness", "mm", "7 – 99"),
    "Insulin": ("2-hour serum insulin", "µU/mL", "14 – 846"),
    "BMI": ("Body mass index = weight (kg) / height (m)²", "kg/m²", "18.2 – 67.1"),
    "DiabetesPedigreeFunction": ("Family-history score (higher = more relatives with diabetes)", "score", "0.08 – 2.42"),
    "Age": ("Age", "years", "21 – 81"),
    "Outcome": ("Target: tested positive for diabetes (WHO criteria)", "0 / 1", "0 = no, 1 = yes"),
}

NICE_NAMES = {"Pregnancies": "Pregnancies", "Glucose": "Glucose", "BloodPressure": "Blood pressure",
              "SkinThickness": "Skin thickness", "Insulin": "Insulin", "BMI": "BMI",
              "DiabetesPedigreeFunction": "Family history", "Age": "Age"}

# ---------------------------------------------------------------- app
MODES = {
    "screening": {"label": "Quick screening", "long": "Quick screening (no lab test)",
                  "features": FEATURES_SCREENING},
    "detailed": {"label": "Detailed", "long": "Detailed (with lab values)",
                 "features": FEATURES_DETAILED},
}

# Probability cut-offs for the three risk levels
LOW_MAX, MEDIUM_MAX = 0.35, 0.65

# Family history question -> pedigree score used by the model
FAMILY_HISTORY = {"None known": 0.2, "Some (cousin, uncle, aunt)": 0.5, "Strong (parent or sibling)": 1.0}
