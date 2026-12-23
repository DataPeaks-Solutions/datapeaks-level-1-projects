# 2 bugs you are likely to hit

## Bug 1: the MLflow UI opens but your runs are not there

**What you see:** `mlflow ui` starts normally, there is no error, but the `readmission-30day`
experiment is missing.

**Why:** you started it from a different folder. MLflow looked for `mlflow.db` in that folder,
did not find one and created a new empty database.

**Fix:** `cd` into the project folder first, then run

    mlflow ui --backend-store-uri sqlite:///mlflow.db

## Bug 2: `UntrustedTypesFoundException` when logging the random forest

**What you see:** logistic regression logs fine, then the random forest run fails with
`Untrusted types found in the file: ['sklearn.tree._tree.Tree']`.

**Why:** MLflow saves scikit-learn models with `skops`, which refuses to load types it has not
been told to trust. A tampered tree file could crash Python, so this is a safety check.

**Fix:** you trained this model yourself, so name that one type:

    mlflow.sklearn.log_model(model, name="model",
                             skops_trusted_types=["sklearn.tree._tree.Tree"])

Do not add trusted types for a model file you got from someone else without checking it.
