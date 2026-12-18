# Top Reported Drugs in FDA Adverse Events

Level 1 | CDA | Pandas, Plotly | DataPeaks Solutions Series 9

## Question
Which drugs and reactions show up most in FDA adverse event reports in 2024?

## Data
openFDA drug adverse events API (api.fda.gov/drug/event).
Snapshot saved in `data/` on the day it was pulled.

## How to run
1. Create a virtual environment and install: `pip install -r requirements.txt`
2. Pull the data: `python fetch_data.py`
3. Make the charts: `python analysis.py`
4. Open the charts in `outputs/`

## What you will see
- `drugs_before`: raw drug names. Aspirin appears under several spellings
- `drugs_after`: names cleaned by removing doses and merging duplicates
- `top_reactions`: the 10 most reported reactions

## Read this before you quote the numbers
These are report counts, not risk. A drug can top the list because many
people take it. A report can list a drug under more than one spelling, so
the cleaned counts are approximate. The data cannot show that a drug
caused a reaction.

## Data source and licence
Data comes from openFDA, which is public domain (CC0). openFDA states that
results are unvalidated and must not be used for medical decisions. This
project is for learning only and is not medical advice.

## Bugs
See `bugs/notes.md` for the mistakes I hit while building this.