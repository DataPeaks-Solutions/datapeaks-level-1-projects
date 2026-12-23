from pathlib import Path
import mlflow
import mlflow.sklearn

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"

enc = pd.read_csv(RAW / "encounters.csv")
pat = pd.read_csv(RAW / "patients.csv")
con = pd.read_csv(RAW / "conditions.csv")

enc["START"] = pd.to_datetime(enc["START"], utc=True)
enc["STOP"] = pd.to_datetime(enc["STOP"], utc=True)

inpatient = enc[enc["ENCOUNTERCLASS"] == "inpatient"]
records = inpatient.sort_values(["PATIENT", "START"]).copy()

latest_stop = records.groupby("PATIENT")["STOP"].cummax()
previous_stop = latest_stop.groupby(records["PATIENT"]).shift(1)
is_new_stay = ~(records["START"] <= previous_stop)
records["stay_id"] = is_new_stay.cumsum()

stays = records.groupby("stay_id").agg(
    PATIENT=("PATIENT", "first"),
    START=("START", "min"),
    STOP=("STOP", "max"),
).reset_index()

next_start = stays.groupby("PATIENT")["START"].shift(-1)
stays["gap_days"] = (next_start - stays["STOP"]).dt.total_seconds() / 86400
stays["readmitted_30d"] = stays["gap_days"].between(0, 30).astype(int)

print("Records:", len(records), "-> Stays:", len(stays))
print("Overlaps left:", (stays["gap_days"] < 0).sum())
print("Readmitted within 30 days:", stays["readmitted_30d"].sum())

info = pat[["Id", "BIRTHDATE", "DEATHDATE", "GENDER"]]
stays = stays.merge(info, left_on="PATIENT", right_on="Id", how="left")

birth = pd.to_datetime(stays["BIRTHDATE"], utc=True)
stays["age"] = (stays["START"] - birth).dt.days // 365
stays["male"] = (stays["GENDER"] == "M").astype(int)
stays["length_of_stay_days"] = (stays["STOP"] - stays["START"]).dt.total_seconds() / 86400

print("Rows:", len(stays))
print(stays.groupby("readmitted_30d")[["age", "male", "length_of_stay_days"]].mean().round(2))
print("Longest stay in days:", round(stays["length_of_stay_days"].max()))

def count_past_year(stays, events):
    dates_by_patient = {p: g["START"] for p, g in events.groupby("PATIENT")}
    counts = []
    for patient, admitted in zip(stays["PATIENT"], stays["START"]):
        dates = dates_by_patient.get(patient)
        if dates is None:
            counts.append(0)
        else:
            one_year_ago = admitted - pd.Timedelta(days=365)
            counts.append(((dates >= one_year_ago) & (dates < admitted)).sum())
    return counts


emergency = enc[enc["ENCOUNTERCLASS"] == "emergency"]
stays["prior_inpatient_1y"] = count_past_year(stays, stays)
stays["prior_emergency_1y"] = count_past_year(stays, emergency)

print(stays.groupby("readmitted_30d")[["prior_inpatient_1y", "prior_emergency_1y"]].mean().round(2))

one = stays[stays["PATIENT"] == "ff7b040b-aa96-4003-8926-3dac8ca8eb05"]
print(one[["START", "prior_inpatient_1y", "readmitted_30d"]].to_string(index=False))

con["START"] = pd.to_datetime(con["START"], utc=True)
con["STOP"] = pd.to_datetime(con["STOP"], utc=True)
diagnoses = con[["PATIENT", "START", "STOP"]].rename(columns={"START": "began", "STOP": "ended"})

pairs = stays[["stay_id", "PATIENT", "START"]].merge(diagnoses, on="PATIENT")
active = pairs[(pairs["began"] <= pairs["START"])
               & (pairs["ended"].isna() | (pairs["ended"] > pairs["START"]))]
stays["active_conditions"] = stays["stay_id"].map(active.groupby("stay_id").size()).fillna(0)

died = pd.to_datetime(stays["DEATHDATE"], utc=True) <= stays["STOP"] + pd.Timedelta(days=1)
too_recent = stays["STOP"] > enc["STOP"].max() - pd.Timedelta(days=30)

FEATURES = ["age", "male", "length_of_stay_days",
            "prior_inpatient_1y", "prior_emergency_1y", "active_conditions"]
data = stays[~died & ~too_recent]
data = data[["PATIENT"] + FEATURES + ["readmitted_30d"]].reset_index(drop=True)
data[FEATURES] = data[FEATURES].astype(float)
data.to_csv(ROOT / "data" / "readmission_dataset.csv", index=False)

print("Ended in death:", died.sum())
print("Too recent:", (too_recent & ~died).sum())
print("Final table:", len(data), "stays,", data["PATIENT"].nunique(), "patients")
print("Readmitted:", round(data["readmitted_30d"].mean() * 100, 1), "%")

splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train_rows, test_rows = next(splitter.split(data, groups=data["PATIENT"]))
train, test = data.iloc[train_rows], data.iloc[test_rows]
print("Train:", len(train), "Test:", len(test))
print("Patients in both:", len(set(train["PATIENT"]) & set(test["PATIENT"])))

models = {
    "dummy_baseline": DummyClassifier(strategy="most_frequent"),
    "logistic_regression": make_pipeline(
        StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)),
    "random_forest": RandomForestClassifier(
        n_estimators=200, max_depth=6, min_samples_leaf=5,
        class_weight="balanced", random_state=42),
}

# Tell MLflow where to save, and which experiment this is
mlflow.set_tracking_uri(f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}")
if mlflow.get_experiment_by_name("readmission-30day") is None:
    mlflow.create_experiment("readmission-30day", artifact_location=(ROOT / "mlruns").as_uri())
mlflow.set_experiment("readmission-30day")

for name, model in models.items():
    with mlflow.start_run(run_name=name):
        model.fit(train[FEATURES], train["readmitted_30d"])
        predicted = model.predict(test[FEATURES])
        risk = model.predict_proba(test[FEATURES])[:, 1]
        actual = test["readmitted_30d"]

        metrics = {
            "accuracy": accuracy_score(actual, predicted),
            "recall": recall_score(actual, predicted),
            "precision": precision_score(actual, predicted, zero_division=0),
            "roc_auc": roc_auc_score(actual, risk),
        }
        mlflow.log_params({"model": name, "split": "by_patient", "train_rows": len(train)})
        if name == "random_forest":
            mlflow.log_params({"n_estimators": model.n_estimators, "max_depth": model.max_depth})
        mlflow.log_metrics(metrics)
        print("Logged", name, "roc_auc:", round(metrics["roc_auc"], 3))
        mlflow.sklearn.log_model(
            model, name="model",
            skops_trusted_types=["sklearn.tree._tree.Tree"])