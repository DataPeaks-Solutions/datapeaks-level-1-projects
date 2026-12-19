# Bugs hit while building this project

1. **Container finishes, but no data folder on my computer**
   The script printed "Saved 5 labels" but nothing appeared in data/.
   Cause: files were written inside the container, which was deleted after it ran (--rm).
   Fix: share a folder with -v "${PWD}/data:/app/data".

2. **"No boxed warning" for ibuprofen, and the wrong product for two other drugs**
   The first search result is not always the label you expect: ibuprofen returned an
   over-the-counter label (OTC labels have no boxed warning), atorvastatin returned the
   amlodipine + atorvastatin combination, omeprazole returned a brand name.
   Fix: look at up to 15 results and keep the first one whose title starts with the drug
   name AND whose document type code is 34391-3 (human prescription drug label).
