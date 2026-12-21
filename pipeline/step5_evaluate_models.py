"""STEP 5 - Evaluate on the unseen test set
Every tuned model is retrained on the full training set and tested once on the 20 % test set.
We report accuracy, precision, recall, F1 and ROC-AUC, draw confusion matrices and ROC curves,
and measure which features matter most (permutation importance).
Output: reports/evaluation.json (read by the app) and reports/figures/evaluation/*.png
"""
import json
import warnings

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.pipeline import Pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier

import _setup
from src import config
from src.data_prep import load_split, make_preprocessor

warnings.filterwarnings("ignore")
_setup.banner(5, "Evaluate on the test set")
ALGOS = {"Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
         "KNN": KNeighborsClassifier(),
         "Decision Tree": DecisionTreeClassifier(class_weight="balanced", random_state=config.RANDOM_STATE),
         "ANN (MLP)": MLPClassifier(max_iter=2000, random_state=config.RANDOM_STATE)}

train, test = load_split()
training = json.loads(config.TRAINING_RESULTS.read_text())
out = config.EVAL_FIG_DIR
out.mkdir(parents=True, exist_ok=True)
evaluation = {}


def metrics(y, pred, proba):
    return {"Accuracy": accuracy_score(y, pred), "Precision": precision_score(y, pred),
            "Recall": recall_score(y, pred), "F1-score": f1_score(y, pred),
            "ROC-AUC": roc_auc_score(y, proba)}


for mode, info in config.MODES.items():
    feats = info["features"]
    Xtr, ytr, Xte, yte = train[feats], train[config.TARGET], test[feats], test[config.TARGET]
    print(f"\n--- {info['long']}")
    table = {}
    for row in training[mode]["cv_results"]:
        params = {f"model__{k}": v for k, v in row["best_params"].items()}
        algo = clone(ALGOS[row["model"]])
        pipe = Pipeline([("prep", make_preprocessor()), ("model", algo)])
        pipe.set_params(**params).fit(Xtr, ytr)
        table[row["model"]] = {k: round(float(v), 3) for k, v in
                               metrics(yte, pipe.predict(Xte), pipe.predict_proba(Xte)[:, 1]).items()}
        m = table[row["model"]]
        print(f"  {row['model']:<20} acc {m['Accuracy']:.3f} | recall {m['Recall']:.3f} | "
              f"F1 {m['F1-score']:.3f} | AUC {m['ROC-AUC']:.3f}")

    best = training[mode]["best"]
    model = joblib.load(config.MODELS_DIR / f"{mode}_model.pkl")
    pred, proba = model.predict(Xte), model.predict_proba(Xte)[:, 1]
    cm = confusion_matrix(yte, pred)
    fpr, tpr, _ = roc_curve(yte, proba)
    imp = permutation_importance(model, Xte, yte, scoring="roc_auc", n_repeats=30,
                                 random_state=config.RANDOM_STATE)
    importance = {f: round(float(v), 4) for f, v in zip(feats, imp.importances_mean)}

    # figures for the written report
    ConfusionMatrixDisplay(cm, display_labels=["No diabetes", "Diabetes"]).plot(cmap="Blues", colorbar=False)
    plt.title(f"Confusion matrix - {info['label']} ({best})"); plt.tight_layout()
    plt.savefig(out / f"{mode}_confusion_matrix.png", dpi=130); plt.close()
    names = list(table)
    x = np.arange(len(names))
    plt.figure(figsize=(8, 4.5))
    for i, k in enumerate(["Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"]):
        plt.bar(x + i * 0.16 - 0.32, [table[n][k] for n in names], width=0.16, label=k)
    plt.xticks(x, names); plt.ylim(0, 1); plt.legend(ncol=5, fontsize=8, loc="lower center")
    plt.title(f"Model comparison on the test set - {info['label']}"); plt.tight_layout()
    plt.savefig(out / f"{mode}_model_comparison.png", dpi=130); plt.close()
    s = sorted(importance.items(), key=lambda kv: kv[1])
    plt.figure(figsize=(6, 4))
    plt.barh([config.NICE_NAMES[k] for k, _ in s], [v for _, v in s], color="#0F6CBD")
    plt.title(f"Feature importance - {info['label']}"); plt.xlabel("Drop in ROC-AUC when shuffled")
    plt.tight_layout(); plt.savefig(out / f"{mode}_feature_importance.png", dpi=130); plt.close()

    # the app tells everyone at MEDIUM risk or above (>= 35 %) to get a blood test
    flag = proba >= config.LOW_MAX
    at_cutoff = {"cutoff": config.LOW_MAX, "Recall": round(float(recall_score(yte, flag)), 3),
                 "Precision": round(float(precision_score(yte, flag)), 3),
                 "Share flagged": round(float(flag.mean()), 3)}
    evaluation[mode] = {
        "best": best, "features": feats, "test_rows": int(len(yte)), "at_test_cutoff": at_cutoff,
        "metrics": table[best], "comparison": table, "confusion_matrix": cm.tolist(),
        "roc": {"fpr": [round(float(v), 4) for v in fpr], "tpr": [round(float(v), 4) for v in tpr]},
        "importance": importance,
        "medians": {f: float(train[f].median()) for f in feats},
        "cv_results": training[mode]["cv_results"],
    }
    print(f"  Selected model ({best}) -> recall {table[best]['Recall']:.3f}, ROC-AUC {table[best]['ROC-AUC']:.3f}")
    print(f"  At the app's 'get a blood test' cut-off ({config.LOW_MAX:.0%}): recall {at_cutoff['Recall']:.3f}, "
          f"precision {at_cutoff['Precision']:.3f}, {at_cutoff['Share flagged']:.0%} of people sent for a test")

plt.figure(figsize=(6, 5))
for mode, info in config.MODES.items():
    e = evaluation[mode]
    plt.plot(e["roc"]["fpr"], e["roc"]["tpr"], label=f"{info['label']} ({e['best']}) AUC={e['metrics']['ROC-AUC']:.2f}")
plt.plot([0, 1], [0, 1], "k--", label="Random guess")
plt.xlabel("False positive rate"); plt.ylabel("True positive rate (recall)")
plt.title("ROC curves"); plt.legend(loc="lower right"); plt.tight_layout()
plt.savefig(out / "roc_curves.png", dpi=130); plt.close()

config.EVALUATION.write_text(json.dumps(evaluation, indent=2))
print(f"\nSaved: {config.EVALUATION.relative_to(config.ROOT)} and charts in "
      f"{out.relative_to(config.ROOT)}")
