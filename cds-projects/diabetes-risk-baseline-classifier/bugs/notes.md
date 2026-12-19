# Bugs hit while building CDS Project 1

## Bug 1: 404 Not Found on the dataset download
- Error: requests.exceptions.HTTPError: 404 Client Error: Not Found for url (archive.ics.uci.edu ... .zip)
- Cause: the direct zip link was wrong, so the server had no file at that address
- Fix: load the dataset with the ucimlrepo package: fetch_ucirepo(id=891)
- Lesson: never trust a hard-coded download link. Use the official loader, or test the link in a browser first.

## Bug 2: 86% accuracy but 0% recall
- Symptom: the do-nothing model (always predicts no diabetes) scores 0.861 accuracy
- Cause: only 13.9% of people in the data have diabetes, so "no" is right most of the time
- Fix: judge the model by recall, precision and ROC AUC, and use class_weight="balanced"
- Result: accuracy 0.732, recall 0.761, precision 0.311, ROC AUC 0.82
- Lesson: on imbalanced data, accuracy lies. Always compare against a dummy baseline.