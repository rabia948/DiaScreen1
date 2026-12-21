# DiaScreen – AI-Based Early Diabetes Risk Screening

Air University, Aerospace & Aviation Campus, Kamra · Department of Computer Science · Artificial Intelligence semester project

DiaScreen estimates a person's risk of diabetes with machine learning and tells them whether they should get a blood test.

- **Quick screening:** uses only things a person already knows (age, height, weight, blood pressure, family history). No lab test is needed.
- **Detailed mode:** also uses lab values (glucose, insulin, skin-fold thickness) for a more accurate estimate.

---

## 1. Project structure

```
DiaScreen/
├── app.py                     ← the web app (Streamlit) – start here after training
├── requirements.txt
├── README.md                  ← this guide
│
├── data/
│   ├── README.md              ← data card: source, columns, quality, limitations
│   ├── raw/diabetes.csv       ← original Pima Indians Diabetes dataset (never edited)
│   ├── processed/             ← created by step 2 (clean file, train.csv, test.csv)
│   └── templates/             ← example CSV for batch screening
│
├── pipeline/                  ← the machine-learning work, one script per step
│   ├── step1_understand_data.py
│   ├── step2_clean_and_split.py
│   ├── step3_visualize_data.py
│   ├── step4_train_models.py
│   ├── step5_evaluate_models.py
│   └── run_all.py             ← runs steps 1–5 in order
│
├── src/                       ← shared code used by the pipeline and the app
│   ├── config.py              ← paths, feature lists, risk thresholds (one place)
│   ├── data_prep.py           ← load, clean, split, preprocessing pipeline
│   ├── predict.py             ← prediction, explanation, advice, batch scoring
│   ├── auth.py                ← user accounts + history (SQLite, hashed passwords)
│   ├── report.py              ← PDF report
│   └── ui.py                  ← shared design: page header, cards, KPI tiles, charts
│
├── views/                     ← one file per app page
│   ├── login.py  dashboard.py  assessment.py  whatif.py  batch.py
│   ├── history.py  dataset.py  performance.py  guide.py  about.py
│   └── common.py
│
├── models/                    ← trained models (created by step 4)
├── reports/                   ← JSON results + charts for your report (steps 1–5)
├── database/                  ← diascreen.db is created automatically
├── assets/                    ← logo and brand image
└── .streamlit/config.toml     ← app colours and theme
```

---

## 2. Step-by-step: how to run it (Windows, VS Code terminal)

Open the `DiaScreen` folder in VS Code, then open a terminal with **Ctrl + `**.

### Step 0 – Set up Python (one time only)
```bash
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```
On macOS or Linux, use `source venv/bin/activate` instead of the second line.

### Steps 1–5 – Build the model
You can run each step separately (recommended the first time, so you can read each step's output):
```bash
python pipeline/step1_understand_data.py
python pipeline/step2_clean_and_split.py
python pipeline/step3_visualize_data.py
python pipeline/step4_train_models.py
python pipeline/step5_evaluate_models.py
```
…or run all five at once with `python pipeline/run_all.py` (about 30 seconds).

| Step | What it does | Output |
|---|---|---|
| **1. Understand the data** | Size, columns, statistics, class balance, impossible zeros | `reports/data_summary.json` |
| **2. Clean and split** | Marks impossible zeros as missing; makes a stratified 80/20 train/test split | `data/processed/*.csv`, `reports/cleaning_report.json` |
| **3. Visualize** | Class balance, missing values, distributions, correlations | `reports/figures/eda/*.png` |
| **4. Train and compare** | Logistic Regression, Random Forest and SVM, tuned with 5-fold cross-validation; picks the best by F2-score | `models/*.pkl`, `reports/training_results.json` |
| **5. Evaluate** | Scores on the unseen test set: confusion matrix, ROC curve, feature importance | `reports/evaluation.json`, `reports/figures/evaluation/*.png` |

### Step 6 – Start the app
```bash
streamlit run app.py
```
The app opens in your browser at http://localhost:8501. Create an account, sign in, and run an assessment.

---

## 3. What is in the app

| Section | Page | What it shows |
|---|---|---|
| Overview | Dashboard | Your latest result, risk trend, shortcuts |
| Screening | New assessment | Form in 3 parts → risk gauge, next step, the factors behind the result, advice, PDF report |
| | What-if simulator | Change weight, blood pressure or glucose and watch the risk move |
| | Batch screening | Upload a CSV and screen a whole group |
| Records | My history | All saved assessments, trend chart, CSV download |
| Data & model | About the dataset | Source, data dictionary, how the data was prepared, charts; raw records in a preview |
| | Model performance | Algorithm comparison, confusion matrix, feature importance, ROC curves |
| Help | Health guide, About | General diabetes information, project details |

---

## 4. Results (test set, 154 people never seen in training)

| Mode | Selected model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| Quick screening (5 features) | SVM | 0.66 | 0.51 | **0.76** | 0.61 | 0.74 |
| Detailed (8 features) | Random Forest | 0.73 | 0.58 | **0.78** | 0.67 | 0.82 |

Without any blood test, the quick model still catches about 3 out of 4 diabetes cases. That makes it useful for deciding *who should get tested*, but it does not replace the test.

---

## 5. Key ideas to explain in your presentation or viva

1. **Impossible zeros:** a glucose or BMI of 0 is not possible, so these zeros are treated as missing values (652 in total).
2. **Stratified split:** the train and test sets keep the same share of diabetes cases (about 35 %).
3. **No data leakage:** missing values are filled with the *training-set* median inside the sklearn `Pipeline`, so the test set never affects training.
4. **Class imbalance:** only 35 % of people have diabetes, so the models use `class_weight="balanced"`.
5. **Model selection with 5-fold cross-validation:** `GridSearchCV` tunes each algorithm on the training set only.
6. **Why F2 and recall:** in screening, missing a sick person (a false negative) is worse than a false alarm. F2 weights recall twice as heavily as precision.
7. **Explanation:** each input is swapped with the median value, and the change in risk shows how much that input pushed the result up or down.
8. **Limitations:** the data covers only women aged 21+ from one community in the USA, so DiaScreen is a screening aid, not a diagnosis.

Dataset details and references are in [`data/README.md`](data/README.md).
