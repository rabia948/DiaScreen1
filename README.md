# DiaScreen – AI-Based Early Diabetes Risk Screening

Air University, Aerospace & Aviation Campus, Kamra · Department of Computer Science · Artificial Intelligence Lab – Complex Computing Activity (CCA), BSCS-F24B (VB)

| | |
|---|---|
| **Team** | Rida Zainab (245145): data, machine learning, evaluation · Rabia Ashraf (245201): app, testing, GitHub |
| **Instructor** | Sir Mustajab Hussain |
| **Algorithm** | Logistic Regression (selected), compared with KNN, Decision Tree and ANN (MLP), all permitted by the brief |
| **Report** | [docs/report/DiaScreen_Report.pdf](docs/report/DiaScreen_Report.pdf) |
| **Slides** | [docs/slides/DiaScreen_Presentation.pptx](docs/slides/DiaScreen_Presentation.pptx) |
| **Workflow diagram** | [docs/diagrams/workflow.png](docs/diagrams/workflow.png) |
| **Screenshots** | [docs/screenshots/](docs/screenshots/) |
| **GitHub** | https://github.com/rabia948/DiaScreen1 |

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
│   ├── history.py  dataset.py  performance.py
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
| **4. Train and compare** | Logistic Regression, KNN, Decision Tree and ANN (MLP) — the algorithms permitted by the brief — tuned with 5-fold cross-validation; keeps only models that pass the sanity check (risk never falls when BMI, BP, age or glucose rise, no jumps over 20 points per unit), then picks the best by F2-score | `models/*.pkl`, `reports/training_results.json` |
| **5. Evaluate** | Scores on the unseen test set: confusion matrix, ROC curve, feature importance | `reports/evaluation.json`, `reports/figures/evaluation/*.png` |

### Step 6 – Start the app
```bash
streamlit run app.py
```
The app opens in your browser at http://localhost:8501. Create an account, sign in, and run an assessment.

---

## Example input and output

| Input (quick screening) | Output |
|---|---|
| Female, 42 years, 160 cm, 92 kg, BP 138/88, 3 pregnancies, some family history | **64 % – MEDIUM risk.** "Get a blood sugar test (fasting glucose or HbA1c) within the next few weeks." Main factors: age +10.2, BMI +8.7 points |
| 23 years, BMI 21.5, lower BP 70, no family history | **10 % – LOW risk** |
| What-if: weight 80 → 68 kg | Risk 51 % → 39 % |
| Batch CSV `data/templates/batch_template.csv` | Table of all people sorted by risk; rows with missing or impossible values are listed and skipped |

## Deployment (Streamlit Community Cloud)

1. Sign in at https://share.streamlit.io with the GitHub account that has access to this repository.
2. **Create app → Deploy a public app from GitHub**: repository `rabia948/DiaScreen1`, branch `main`, main file `app.py`.
3. Under **Advanced settings**, choose Python 3.12, then click **Deploy**.
4. On the first visit the app trains the models itself (about 1–2 minutes), then shows the sign-in screen.

Note: on the free cloud the SQLite database is reset whenever the app restarts, so accounts and history are not permanent there.

## 3. What is in the app

| Page | What it shows |
|---|---|
| Dashboard | Latest result and risk trend |
| New assessment | Quick or detailed form → risk gauge, next step, factors, advice, PDF report |
| What-if simulator | Change weight, blood pressure or glucose and see the new risk |
| Batch screening | Upload a CSV and screen a group |
| My history | All saved assessments |
| Dataset | Columns, missing values, charts, records |
| Model performance | Algorithm comparison, confusion matrix, feature importance, ROC curve |

---

## 4. Results (test set, 154 people never seen in training)

| Mode | Selected model | Accuracy | Precision | Recall | F1 | ROC-AUC | Recall at 35 % cut-off |
|---|---|---|---|---|---|---|---|
| Quick screening (5 features) | Logistic Regression | 0.68 | 0.54 | **0.69** | 0.60 | 0.73 | **0.89** |
| Detailed (8 features) | Logistic Regression | 0.71 | 0.57 | **0.67** | 0.61 | 0.81 | **0.89** |

Metrics in the first columns use the standard 50 % cut-off. The app itself advises a blood test from 35 % risk (medium or high); at that cut-off both models catch about 9 out of 10 diabetes cases, at the cost of sending more people for a test. That makes it useful for deciding *who should get tested*, but it does not replace the test.

---

## 5. Key ideas to explain in your presentation or viva

1. **Impossible zeros:** a glucose or BMI of 0 is not possible, so these zeros are treated as missing values (652 in total).
2. **Stratified split:** the train and test sets keep the same share of diabetes cases (about 35 %).
3. **No data leakage:** missing values are filled with the *training-set* median inside the sklearn `Pipeline`, so the test set never affects training.
4. **Class imbalance:** only 35 % of people have diabetes, so the models use `class_weight="balanced"`.
5. **Model selection with 5-fold cross-validation:** `GridSearchCV` tunes each algorithm on the training set only.
6. **Why F2 and recall:** in screening, missing a sick person (a false negative) is worse than a false alarm. F2 weights recall twice as heavily as precision.
7. **Explanation:** each input is swapped with the median value, and the change in risk shows how much that input pushed the result up or down.
8. **Sanity check before choosing a model (main design conflict):** the what-if simulator changes one value at a time, so the model must react sensibly. The Decision Tree had the highest recall, but its risk *fell* as age or glucose rose and jumped by up to 70 points for a one-unit change; KNN and the ANN also lowered risk as some values rose. Only Logistic Regression passed, so it was selected even though its F2 is lower. Only models that pass the check can be selected.
9. **Blood pressure:** people know their BP as two numbers (e.g. 120/80). The app asks for both and shows the BP category, but only the lower (diastolic) number goes into the model, because that is the only one in the dataset.
10. **Limitations:** the data covers only women aged 21+ from one community in the USA, so DiaScreen is a screening aid, not a diagnosis.

Dataset details and references are in [`data/README.md`](data/README.md).
