# Data card – Pima Indians Diabetes Database

| | |
|---|---|
| **Name** | Pima Indians Diabetes Database |
| **Original owner** | National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK), USA |
| **Donated by** | Vincent Sigillito, Applied Physics Laboratory, Johns Hopkins University (1990) |
| **Public copies** | UCI Machine Learning Repository / Kaggle ("Pima Indians Diabetes Database") |
| **Reference** | Smith, J.W., Everhart, J.E., Dickson, W.C., Knowler, W.C. & Johannes, R.S. (1988). *Using the ADAP learning algorithm to forecast the onset of diabetes mellitus.* Proc. Symposium on Computer Applications and Medical Care, pp. 261–265. IEEE Computer Society Press. |
| **Population** | Females, at least 21 years old, of Pima Indian heritage, living near Phoenix, Arizona |
| **Size** | 768 people × 8 measurements + 1 target |
| **Target** | `Outcome` – 1 = tested positive for diabetes (WHO criteria), 0 = negative |
| **Class balance** | 500 negative (65.1 %) · 268 positive (34.9 %) |

## Columns

| Column | Meaning | Unit | Valid range* | Quick model | Detailed model |
|---|---|---|---|:-:|:-:|
| Pregnancies | Number of times pregnant | count | 0 – 17 | ✔ | ✔ |
| Glucose | Plasma glucose 2 h after an oral glucose tolerance test | mg/dL | 44 – 199 | | ✔ |
| BloodPressure | Diastolic blood pressure | mm Hg | 24 – 122 | ✔ | ✔ |
| SkinThickness | Triceps skin-fold thickness | mm | 7 – 99 | | ✔ |
| Insulin | 2-hour serum insulin | µU/mL | 14 – 846 | | ✔ |
| BMI | Body mass index | kg/m² | 18.2 – 67.1 | ✔ | ✔ |
| DiabetesPedigreeFunction | Family-history score | score | 0.08 – 2.42 | ✔ | ✔ |
| Age | Age | years | 21 – 81 | ✔ | ✔ |
| Outcome | Diabetes (target) | 0 / 1 | – | target | target |

\* after removing impossible zeros.

## Data quality

The file has no blank cells, but **652 values are stored as 0 where 0 is impossible** (they were simply not recorded):

| Column | Zeros | Share |
|---|---:|---:|
| Insulin | 374 | 48.7 % |
| SkinThickness | 227 | 29.6 % |
| BloodPressure | 35 | 4.6 % |
| BMI | 11 | 1.4 % |
| Glucose | 5 | 0.7 % |

## Folders

```
data/
├── raw/diabetes.csv            original file – never edited
├── processed/                  created by pipeline step 2
│   ├── diabetes_clean.csv      impossible zeros replaced with empty (missing) values
│   ├── train.csv               614 rows (80 %, stratified)
│   └── test.csv                154 rows (20 %, stratified) – only used in step 5
└── templates/batch_template.csv   example file for Batch Screening
```

Missing values are filled with the **median of the training set** inside the model pipeline, so the test set never influences training.

## Limitations

- Women only, one community, ages 21–81 → results for men, children or other populations are less reliable.
- Data collected decades ago in the USA; it is used here to demonstrate the method, not as a Pakistani reference population.
- Insulin and skin thickness are missing for a large share of people.
