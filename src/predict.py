"""Loading the trained models, predicting risk, explaining it and giving advice."""
import json

import joblib
import numpy as np
import pandas as pd

from src import config
from src.data_prep import replace_invalid_zeros


def models_ready():
    return all((config.MODELS_DIR / f"{m}_model.pkl").exists() for m in config.MODES) \
        and config.EVALUATION.exists()


def load_models():
    models = {m: joblib.load(config.MODELS_DIR / f"{m}_model.pkl") for m in config.MODES}
    evaluation = json.loads(config.EVALUATION.read_text())
    return models, evaluation


def probability(model, row, features):
    """Probability (0-1) that this person has diabetes."""
    X = replace_invalid_zeros(pd.DataFrame([row])[features])
    return float(model.predict_proba(X)[0][1])


# Features where a higher value should never lower the predicted risk
RISK_FACTORS = ["BMI", "BloodPressure", "Age", "Glucose"]


def risk_behaviour(model, X, features, n_people=40):
    """Sanity check used when choosing a model. For a sample of real people, raise each risk factor
    one unit at a time (from the 5th percentile to 20 % above the highest value in the data) and record
      max_drop - the biggest fall in risk while the factor goes up (a sensible model: about 0)
      max_jump - the biggest change in risk caused by a single one-unit step."""
    sample = X.sample(min(n_people, len(X)), random_state=config.RANDOM_STATE)
    out = {"max_drop": 0.0, "drop_feature": None, "max_jump": 0.0, "jump_feature": None}
    for f in [f for f in RISK_FACTORS if f in features]:
        col = X[f].dropna()
        grid = np.arange(np.floor(col.quantile(.05)), col.max() * 1.2 + 1, 1.0)
        rows = pd.concat([sample.assign(**{f: v}) for v in grid], ignore_index=True)
        p = model.predict_proba(rows[features])[:, 1].reshape(len(grid), len(sample))
        drop = float(np.max(np.maximum.accumulate(p, axis=0) - p))
        jump = float(np.abs(np.diff(p, axis=0)).max())
        if drop >= out["max_drop"]:
            out["max_drop"], out["drop_feature"] = drop, f
        if jump >= out["max_jump"]:
            out["max_jump"], out["jump_feature"] = jump, f
    return out


def risk_level(p):
    if p < config.LOW_MAX:
        return "LOW"
    if p < config.MEDIUM_MAX:
        return "MEDIUM"
    return "HIGH"


def explain(model, row, features, medians):
    """How much each factor pushes the risk up (+) or down (-) compared with a typical
    person: replace one value at a time with the training median and see what changes."""
    base = probability(model, row, features)
    effects = {}
    for f in features:
        changed = dict(row)
        changed[f] = medians[f]
        effects[config.NICE_NAMES[f]] = base - probability(model, changed, features)
    return pd.Series(effects).sort_values(key=abs, ascending=False)


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal weight"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def bp_category(systolic, diastolic):
    """Blood pressure category (American Heart Association, 2017)."""
    if not systolic or not diastolic:
        return "Not known"
    if systolic > 180 or diastolic > 120:
        return "Hypertensive crisis"
    if systolic >= 140 or diastolic >= 90:
        return "High, stage 2"
    if systolic >= 130 or diastolic >= 80:
        return "High, stage 1"
    if systolic >= 120:
        return "Elevated"
    return "Normal"


def bp_text(systolic, diastolic):
    """'120/80 mm Hg (Normal)' or 'not known'."""
    if not systolic or not diastolic:
        return "not known"
    return f"{systolic}/{diastolic} mm Hg ({bp_category(systolic, diastolic)})"


def next_step(level):
    return {
        "LOW": "Your risk looks low. No urgent test is needed — keep healthy habits and have a "
               "routine blood sugar check at your next regular visit.",
        "MEDIUM": "Your risk is moderate. Get a blood sugar test (fasting glucose or HbA1c) "
                  "within the next few weeks.",
        "HIGH": "Your risk looks high. Please see a doctor soon for a blood sugar test "
                "(fasting glucose or HbA1c) and a full check-up.",
    }[level]


def advice(age, bmi, systolic, diastolic, family, mode):
    tips = []
    cat = bmi_category(bmi)
    if cat in ("Overweight", "Obese"):
        tips.append(f"Your BMI ({bmi:.1f}) is in the {cat.lower()} range. Losing even 5–7 % of "
                    "body weight noticeably lowers diabetes risk.")
    cat_bp = bp_category(systolic, diastolic)
    if cat_bp == "Hypertensive crisis":
        tips.append(f"Your blood pressure ({systolic}/{diastolic}) is dangerously high. If you also have chest pain, "
                    "shortness of breath, weakness or vision changes, get emergency care now; otherwise recheck "
                    "it in a few minutes and see a doctor today.")
    elif cat_bp.startswith("High"):
        tips.append(f"Your blood pressure ({systolic}/{diastolic}) is in the {cat_bp.lower()} range. Reduce salt "
                    "and have it checked by a doctor.")
    elif cat_bp == "Elevated":
        tips.append(f"Your blood pressure ({systolic}/{diastolic}) is slightly elevated. Less salt and more "
                    "activity can bring it back to normal.")
    if family != "None known":
        tips.append("Diabetes runs in your family, so a yearly blood sugar test is important for you.")
    if age >= 45:
        tips.append("Adults over 45 should have their blood sugar tested regularly, even without symptoms.")
    tips += ["Walk briskly or exercise for about 30 minutes on most days.",
             "Cut down on sugary drinks, sweets and fried food; eat more vegetables, whole grains and pulses.",
             "Sleep 7–8 hours a night and avoid smoking."]
    if mode == "screening":
        tips.append("This quick screening did not use a blood test — only a blood test can confirm diabetes.")
    return tips


# ------------------------------------------------------------ comparison with the dataset
def percentile(df, col, value):
    s = df[col].dropna()
    return float((s < value).mean() * 100)


def similar_people(df, age, bmi, age_tol=7, bmi_tol=3):
    m = df[df["Age"].between(age - age_tol, age + age_tol) & df["BMI"].between(bmi - bmi_tol, bmi + bmi_tol)]
    if len(m) < 10:
        return None
    return {"n": int(len(m)), "rate": float(m[config.TARGET].mean()), "overall": float(df[config.TARGET].mean())}


# ------------------------------------------------------------ batch screening
FAMILY_WORDS = {"none": 0.2, "some": 0.5, "strong": 1.0}


def batch_predict(models, raw):
    """Score every row of an uploaded table. Returns (results DataFrame or None, list of problems)."""
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]
    for col in ["Age", "Pregnancies"]:
        if col not in df.columns:
            return None, [f"Missing required column: {col}"]
    if "Diastolic" in df.columns:          # separate upper / lower columns
        df["BloodPressure"] = df["Diastolic"]
    elif "BloodPressure" in df.columns:    # "120/80" -> 80 (the model uses the lower number)
        df["BloodPressure"] = df["BloodPressure"].astype(str).str.split("/").str[-1].str.strip()
    else:
        return None, ["Add a BloodPressure column (for example 120/80), or Systolic and Diastolic columns."]
    if "BMI" not in df.columns:
        if {"Height_cm", "Weight_kg"} <= set(df.columns):
            h = pd.to_numeric(df["Height_cm"], errors="coerce") / 100
            df["BMI"] = (pd.to_numeric(df["Weight_kg"], errors="coerce") / h ** 2).round(1)
        else:
            return None, ["Add a BMI column, or Height_cm and Weight_kg columns."]
    if "DiabetesPedigreeFunction" not in df.columns:
        if "FamilyHistory" not in df.columns:
            return None, ["Add a FamilyHistory column (None / Some / Strong)."]
        df["DiabetesPedigreeFunction"] = (df["FamilyHistory"].astype(str).str.strip().str.lower()
                                          .str.split().str[0].map(FAMILY_WORDS))
    for c in ["Age", "BMI", "BloodPressure", "Pregnancies", "DiabetesPedigreeFunction",
              "Glucose", "Insulin", "SkinThickness"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    out, problems = [], []
    for i, r in df.iterrows():
        line = i + 2  # row number as seen in Excel (header is row 1)
        if pd.isna(r["Age"]) or pd.isna(r["BMI"]) or pd.isna(r["DiabetesPedigreeFunction"]):
            problems.append(f"Row {line}: age, BMI or family history missing — skipped.")
            continue
        if not 18 <= r["Age"] <= 100:
            problems.append(f"Row {line}: age {r['Age']:.0f} is outside 18–100 — skipped.")
            continue
        row = {k: (0 if pd.isna(r.get(k, np.nan)) else r[k]) for k in config.FEATURES_DETAILED if k in df.columns}
        row.setdefault("Pregnancies", 0)
        has_lab = "Glucose" in df.columns and not pd.isna(r["Glucose"]) and r["Glucose"] > 0
        mode = "detailed" if has_lab else "screening"
        for k in config.FEATURES_DETAILED:
            row.setdefault(k, 0)
        p = probability(models[mode], row, config.MODES[mode]["features"])
        out.append({"Name": r["Name"] if "Name" in df.columns else f"Row {line}",
                    "Age": int(r["Age"]), "BMI": round(float(r["BMI"]), 1),
                    "Model": config.MODES[mode]["label"], "Risk %": round(p * 100, 1), "Level": risk_level(p)})
    return pd.DataFrame(out), problems
