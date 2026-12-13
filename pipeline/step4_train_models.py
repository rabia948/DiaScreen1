"""STEP 4 - Train and compare models
For each mode (quick screening and detailed) three algorithms are trained:
Logistic Regression, Random Forest and SVM. Each one is tuned with 5-fold cross-validation
(GridSearchCV) on the TRAINING set only. The best model is the one with the highest
cross-validated F2-score. F2 is like F1 but counts recall twice as much as precision, because
missing a person with diabetes is worse than a false alarm.
Output: models/screening_model.pkl, models/detailed_model.pkl, reports/training_results.json
"""
import json
import warnings

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import fbeta_score, make_scorer
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

import _setup
from src import config
from src.data_prep import load_split, make_preprocessor

warnings.filterwarnings("ignore")
_setup.banner(4, "Train and compare models")

CANDIDATES = {
    "Logistic Regression": (LogisticRegression(max_iter=1000, class_weight="balanced"),
                            {"model__C": [0.01, 0.1, 1, 10]}),
    "Random Forest": (RandomForestClassifier(class_weight="balanced", random_state=config.RANDOM_STATE),
                      {"model__n_estimators": [100, 200], "model__max_depth": [3, 5, 8],
                       "model__min_samples_leaf": [3, 10]}),
    "SVM": (SVC(probability=True, class_weight="balanced", random_state=config.RANDOM_STATE),
            {"model__C": [0.1, 1, 5], "model__kernel": ["rbf", "linear"]}),
}

SCORING = {"f2": make_scorer(fbeta_score, beta=2), "recall": "recall", "f1": "f1",
           "roc_auc": "roc_auc", "accuracy": "accuracy"}

train, _ = load_split()
cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
config.MODELS_DIR.mkdir(exist_ok=True)
results = {}

for mode, info in config.MODES.items():
    print(f"\n--- {info['long']} | features: {', '.join(info['features'])}")
    X, y = train[info["features"]], train[config.TARGET]
    rows = []
    best_name, best_search = None, None
    for name, (model, grid) in CANDIDATES.items():
        pipe = Pipeline([("prep", make_preprocessor()), ("model", model)])
        search = GridSearchCV(pipe, grid, cv=cv, n_jobs=1, refit="f2", scoring=SCORING)
        search.fit(X, y)
        i = search.best_index_
        cvr = {m: round(float(search.cv_results_[f"mean_test_{m}"][i]), 3)
               for m in SCORING}
        rows.append({"model": name, "best_params": {k.replace("model__", ""): v
                                                    for k, v in search.best_params_.items()}, **cvr})
        print(f"  {name:<20} CV F2 {cvr['f2']:.3f} | recall {cvr['recall']:.3f} | "
              f"F1 {cvr['f1']:.3f} | ROC-AUC {cvr['roc_auc']:.3f}")
        key = (cvr["f2"], cvr["roc_auc"])
        if best_search is None or key > best_key:
            best_name, best_search, best_key = name, search, key
    joblib.dump(best_search.best_estimator_, config.MODELS_DIR / f"{mode}_model.pkl")
    print(f"  -> selected: {best_name}  (saved models/{mode}_model.pkl)")
    results[mode] = {"best": best_name, "features": info["features"], "cv_results": rows}

config.TRAINING_RESULTS.write_text(json.dumps(results, indent=2, default=str))
print(f"\nSaved: {config.TRAINING_RESULTS.relative_to(config.ROOT)}")
