"""STEP 4 - Train and compare models
Only the algorithms permitted by the CCA brief are used: Logistic Regression, K-Nearest Neighbors,
Decision Tree and an Artificial Neural Network (multi-layer perceptron). Each is tuned with 5-fold
cross-validation (GridSearchCV) on the TRAINING set only. F2 is like F1 but counts recall twice as
much as precision, because missing a person with diabetes is worse than a false alarm.

Model choice has two parts:
  1. Sanity check. The app has a what-if simulator, so the model must behave sensibly when one
     value is changed:
       a. when BMI, blood pressure, age or glucose go UP, the risk must not go DOWN (by more than
          2 points). Models that fail this show, for example, a lower risk at 200 kg than at 120 kg.
       b. no sudden jumps: a change of one unit (1 BMI point, 1 mm Hg, 1 year, 1 mg/dL) must not
          move the risk by more than 20 points.
  2. Among the models that pass, the one with the highest cross-validated F2-score is selected.
This is a deliberate trade-off: the Decision Tree has the highest recall, but its risk jumps and
even falls as values rise, so it cannot be trusted in the simulator.
Output: models/screening_model.pkl, models/detailed_model.pkl, reports/training_results.json
"""
import json
import warnings

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import fbeta_score, make_scorer
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier

import _setup
from src import config
from src.data_prep import load_split, make_preprocessor
from src.predict import risk_behaviour

warnings.filterwarnings("ignore")
_setup.banner(4, "Train and compare models")

MAX_DROP = 0.02  # 1a: risk may fall by at most 2 points when a risk factor goes up
MAX_JUMP = 0.20  # 1b: one unit of change may move the risk by at most 20 points


def candidates(features):
    return {
        "Logistic Regression": (LogisticRegression(max_iter=1000, class_weight="balanced"),
                                {"model__C": [0.01, 0.1, 1, 10]}),
        "KNN": (KNeighborsClassifier(),
                {"model__n_neighbors": [15, 25, 41, 61], "model__weights": ["uniform", "distance"]}),
        "Decision Tree": (DecisionTreeClassifier(class_weight="balanced", random_state=config.RANDOM_STATE),
                          {"model__max_depth": [3, 4, 5, 6], "model__min_samples_leaf": [5, 10, 20, 40]}),
        "ANN (MLP)": (MLPClassifier(max_iter=2000, random_state=config.RANDOM_STATE),
                      {"model__hidden_layer_sizes": [(8,), (16,), (16, 8)], "model__alpha": [0.01, 0.1, 1.0]}),
    }


SCORING = {"f2": make_scorer(fbeta_score, beta=2), "recall": "recall", "f1": "f1",
           "roc_auc": "roc_auc", "accuracy": "accuracy"}

train, _ = load_split()
cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
config.MODELS_DIR.mkdir(exist_ok=True)
results = {}


def report(name, cvr, pipe, X, feats, params):
    """Run the sanity check, print one line and return the row for training_results.json."""
    b = risk_behaviour(pipe, X, feats)
    sane = b["max_drop"] <= MAX_DROP and b["max_jump"] <= MAX_JUMP
    if sane:
        verdict = "pass"
    elif b["max_drop"] > MAX_DROP:
        verdict = f"FAIL (risk falls {b['max_drop']:.0%} as {b['drop_feature']} rises)"
    else:
        verdict = f"FAIL (risk jumps {b['max_jump']:.0%} for 1 unit of {b['jump_feature']})"
    print(f"  {name:<20} CV F2 {cvr['f2']:.3f} | recall {cvr['recall']:.3f} | F1 {cvr['f1']:.3f} | "
          f"ROC-AUC {cvr['roc_auc']:.3f} | sanity {verdict}")
    return {"model": name, "best_params": params, **cvr, "max_risk_drop": round(b["max_drop"], 3),
            "max_risk_jump": round(b["max_jump"], 3), "sanity_check": sane}


for mode, info in config.MODES.items():
    feats = info["features"]
    print(f"\n--- {info['long']} | features: {', '.join(feats)}")
    X, y = train[feats], train[config.TARGET]
    rows, fitted = [], {}
    for name, (model, grid) in candidates(feats).items():
        pipe = Pipeline([("prep", make_preprocessor()), ("model", model)])
        search = GridSearchCV(pipe, grid, cv=cv, n_jobs=1, refit="f2", scoring=SCORING).fit(X, y)
        i = search.best_index_
        cvr = {m: round(float(search.cv_results_[f"mean_test_{m}"][i]), 3) for m in SCORING}
        params = {k.replace("model__", ""): v for k, v in search.best_params_.items()}
        fitted[name] = search.best_estimator_
        rows.append(report(name, cvr, search.best_estimator_, X, feats, params))

    best = max(rows, key=lambda r: (r["sanity_check"], r["f2"], r["roc_auc"]))
    joblib.dump(fitted[best["model"]], config.MODELS_DIR / f"{mode}_model.pkl")
    print(f"  -> selected: {best['model']}  (saved models/{mode}_model.pkl)")
    results[mode] = {"best": best["model"], "features": feats, "cv_results": rows}

config.TRAINING_RESULTS.write_text(json.dumps(results, indent=2, default=str))
print(f"\nSaved: {config.TRAINING_RESULTS.relative_to(config.ROOT)}")
