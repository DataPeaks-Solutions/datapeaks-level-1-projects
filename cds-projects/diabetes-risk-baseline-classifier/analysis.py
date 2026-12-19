import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/diabetes_binary.csv")
X = df.drop(columns="Diabetes_binary")
y = df["Diabetes_binary"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
pred = dummy.predict(X_test)
print("Dummy accuracy:", round(accuracy_score(y_test, pred), 3))
print("Dummy recall  :", round(recall_score(y_test, pred), 3))

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

logreg = make_pipeline(
    StandardScaler(),
    LogisticRegression(class_weight="balanced", max_iter=1000),
).fit(X_train, y_train)

pred = logreg.predict(X_test)
proba = logreg.predict_proba(X_test)[:, 1]
print("LogReg accuracy :", round(accuracy_score(y_test, pred), 3))
print("LogReg recall   :", round(recall_score(y_test, pred), 3))
print("LogReg precision:", round(precision_score(y_test, pred), 3))
print("LogReg ROC AUC  :", round(roc_auc_score(y_test, proba), 3))

import plotly.express as px

results = pd.DataFrame({
    "model": ["Dummy (always no)", "Logistic regression"] * 2,
    "metric": ["Accuracy", "Accuracy", "Recall", "Recall"],
    "score": [
        accuracy_score(y_test, dummy.predict(X_test)),
        accuracy_score(y_test, logreg.predict(X_test)),
        recall_score(y_test, dummy.predict(X_test)),
        recall_score(y_test, logreg.predict(X_test)),
    ],
})
results.to_csv("outputs/model_comparison.csv", index=False)

fig = px.bar(
    results, x="metric", y="score", color="model", barmode="group",
    text=results["score"].round(2),
    title="Accuracy looks fine. Recall tells the truth.",
)
fig.write_html("outputs/model_comparison.html")
fig.write_image("outputs/model_comparison.png", width=1080, height=1080)
print("Saved model_comparison")

coefs = pd.Series(logreg[-1].coef_[0], index=X.columns)
top = coefs.reindex(coefs.abs().sort_values(ascending=False).index).head(8)
top = top.sort_values()
top.rename("coefficient").to_csv("outputs/top_risk_factors.csv")

fig2 = px.bar(
    x=top.values, y=top.index, orientation="h",
    title="What the baseline leans on most",
)
fig2.update_layout(
    xaxis_title="Pull toward diabetes (scaled)", yaxis_title=""
)
fig2.write_html("outputs/top_risk_factors.html")
fig2.write_image("outputs/top_risk_factors.png", width=1080, height=1080)
print("Saved top_risk_factors")
print(top.round(2))