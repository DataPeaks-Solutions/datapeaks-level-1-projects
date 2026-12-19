# Diabetes Risk Baseline Classifier

DataPeaks Series 9 | CDS | Level 1 (Spark)

**Question:** can a simple model flag who is at higher risk of diabetes from survey answers, and how do we judge it honestly?

## Data
- CDC Diabetes Health Indicators, from the CDC BRFSS health survey (UCI ML Repository, dataset 891)
- 253,680 people, 21 survey features, target Diabetes_binary (0 = no, 1 = yes)
- Only 13.9% of people have diabetes, and there are no missing values

## Method
1. fetch_data.py downloads the data into data/
2. analysis.py makes an 80/20 split, then compares two models:
   - Dummy: always predicts "no diabetes"
   - Logistic regression: scaled features, class_weight="balanced"
3. Charts and tables are saved in outputs/

## Results (20% test set)

| Model | Accuracy | Recall | Precision | ROC AUC |
|---|---|---|---|---|
| Dummy (always no) | 0.861 | 0.000 | - | - |
| Logistic regression | 0.732 | 0.761 | 0.311 | 0.82 |

## Honest read
- Accuracy lies on imbalanced data: the dummy scores 86% and finds nobody
- The baseline catches about 3 in 4 people with diabetes, but only about 1 in 3 flagged people actually has it
- Strongest pulls: general health, BMI, age, high blood pressure, high cholesterol
- These are patterns in self-reported survey answers, not causes. For example, heavy drinking shows a negative pull, which does not mean alcohol protects anyone.

## Run it
    pip install -r requirements.txt
    python fetch_data.py
    python analysis.py

## Licence and disclaimer
- Data: CDC BRFSS survey, shared on the UCI ML Repository under CC BY 4.0. Please credit CDC BRFSS and UCI.
- Educational project only. Not medical advice and not for medical decisions.