# Readmission Model Tracked with MLflow

DataPeaks Series 9 · MLE · Level 1 (Spark) · MLflow, scikit-learn

**Question:** when a patient leaves hospital, can we flag who is likely to be admitted again
within 30 days? Three models are trained and every run is tracked in MLflow.

## Run it

```powershell
pip install -r requirements.txt
python fetch_data.py
python train.py
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Then open http://127.0.0.1:5000 and click the `readmission-30day` experiment.
Run every command from this folder.

## What happens

1. `fetch_data.py` downloads a 10,000-patient Synthea sample and keeps 3 tables.
2. `train.py` joins overlapping inpatient records (9,584 records become 8,845 stays),
   labels each stay, and builds 6 features known by discharge.
3. Each patient goes entirely into train or entirely into test.
4. Every model is one MLflow run: parameters, metrics and the saved model.

## Results (test set)

| Model | Accuracy | Recall | Precision | ROC AUC |
|---|---|---|---|---|
| Dummy (always "no") | 0.822 | 0.000 | 0.000 | 0.500 |
| Logistic regression | 0.838 | 0.758 | 0.531 | 0.879 |
| Random forest | 0.862 | 0.903 | 0.570 | 0.923 |

The dummy model scores 82% accuracy and finds no readmissions, so do not judge by accuracy.
The random forest finds 243 of the 269 readmissions, but only 57% of its alarms are right.

## Read the score honestly

These scores are far better than you should expect on real patients. The data is simulated,
and readmissions cluster in a few repeat-treatment groups (for example, lung cancer stays),
which a model learns easily. A few simulated stays are also unrealistically long. Some readmissions would be **planned** readmissions, which real
hospital quality measures treat separately. This project teaches experiment tracking;
it is not a clinical model.

## Hit an error?

See [bugs/notes.md](bugs/notes.md) for the 2 problems you are most likely to meet.

## Data dictionary (`data/readmission_dataset.csv`)

| Column | Meaning |
|---|---|
| PATIENT | Synthetic patient ID (used only to split the data) |
| age | Age in years at admission |
| male | 1 = male, 0 = female |
| length_of_stay_days | Admission to discharge |
| prior_inpatient_1y | Hospital stays started in the previous 365 days |
| prior_emergency_1y | Emergency visits in the previous 365 days |
| active_conditions | Conditions open on the admission date |
| readmitted_30d | 1 = admitted again within 30 days of discharge (target) |

Stays ending in death, and stays with under 30 days of follow-up, are removed.

## Data source

[Synthea](https://github.com/synthetichealth/synthea-sample-data) 10k COVID-19 sample, from
MITRE's open-source patient simulator. No real people. The data is not copied into this repo;
the script downloads it.

Citation: Walonoski J. et al., "Synthea Novel coronavirus (COVID-19) model and synthetic data
set", Intelligence-Based Medicine, 2020.

**Disclaimer:** For learning only. Not for medical decisions.
