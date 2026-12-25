# Trial Finder with Function Calling

Ask in plain English, and a small AI model on your own laptop searches the live ClinicalTrials.gov registry for trials that are recruiting.

**DataPeaks Solutions · Series 9 Project Builds · Agentic AI · Level 1**

> For learning only. This is not medical advice, and it does not check whether anyone qualifies for a trial. Always read the official trial page and speak to a doctor.

## How it works

1. You type a question, such as `I have type 2 diabetes and live in Hyderabad`.
2. The model (`llama3.2:3b`) replies with a request: `search_trials(condition="type 2 diabetes", city="Hyderabad")`.
3. Python runs that search on the ClinicalTrials.gov API and filters the results.
4. The model reads the filtered list and writes the answer.
5. Python prints the official links, so the trial IDs are never typed by the model.

The model never touches the internet. It only asks, and your code decides what runs.

## Run it

You need Python 3.10 or later and [Ollama](https://ollama.com). It was built on a laptop with 8 GB RAM and no separate GPU.

```
ollama pull llama3.2:3b
pip install -r requirements.txt
python trial_finder.py
```

## Result

Question: type 2 diabetes in Hyderabad, run on 26 December 2026.

| Step | Trials |
|---|---|
| Returned by the registry | 12 |
| With a site in Hyderabad, India | 11 |
| After removing titles that say "without type 2 diabetes" | 9 |

The registry changes often, so your numbers will differ.

## Known limits

- Only trial titles are checked for "without <condition>". Age, blood tests, other medicines and all other entry rules are not checked.
- Some results may still not suit the person asking.
- The search covers India only, unless you change `country` in the code.
- Only the first 20 registry matches are read.
- A trial marked as recruiting may not be recruiting at every one of its sites.
- A small model can misread a question. Check the `Model asked for:` line.

## Bugs

See [bugs/notes.md](bugs/notes.md).

## Data

[ClinicalTrials.gov](https://clinicaltrials.gov) API v2, U.S. National Library of Medicine. Listing on the registry does not mean a study has been reviewed or approved by the U.S. government.
