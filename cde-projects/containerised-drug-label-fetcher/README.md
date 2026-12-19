# Containerised Drug Label Fetcher

DataPeaks Series 9 · CDE · Level 1 (Spark) · Docker, Python

Fetches the current FDA label for five common drugs from the DailyMed API, extracts the
**Indications** and **Boxed Warning** sections, and saves them as JSON and CSV. The whole
thing runs inside a Docker container, so it behaves the same on any computer.

## Run it

Install Docker Desktop, then from this folder:

```powershell
docker build -t drug-label-fetcher .
docker run --rm -v "${PWD}/data:/app/data" drug-label-fetcher
```

Results appear in `data/drug_labels.json` and `data/drug_labels.csv`.

## How it works

1. `fetch_labels.py` asks DailyMed for the latest label of each drug in `DRUGS`.
2. It downloads each label (SPL XML) and picks out the sections by their LOINC codes
   (34067-9 Indications, 34066-1 Boxed Warning).
3. The `Dockerfile` packages Python, the `requests` library and the script into one image.
4. `-v` shares the container's `data` folder with your computer so you can open the output.

## Data source and licence

Drug labels come from [DailyMed](https://dailymed.nlm.nih.gov/), run by the U.S. National
Library of Medicine. Labels are U.S. government information and are public.

**Disclaimer:** For learning only. Label text is shown as published and may be out of date.
Not medical advice. Always read the full, current label and ask a doctor or pharmacist.
