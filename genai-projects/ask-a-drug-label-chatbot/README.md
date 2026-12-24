# Ask-a-Drug-Label Chatbot (Local LLM)

DataPeaks Series 9 · GenAI · Level 1 (Spark) · Ollama, Llama 3.2 1B, Python

A small chatbot that runs on your own laptop and answers questions from **real drug labels**.
It finds the drug in your question, gives the model that label with strict rules, and prints a
link to the source under every answer from a label.

## The idea

We asked the same model "What is metformin used for?" in two ways:

| | Answer |
|---|---|
| Without the label | type 2 diabetes, PCOS, weight loss and "certain types of epilepsy" |
| With the label and rules | "Metformin is used for the treatment of type 2 diabetes mellitus." |

Epilepsy is not an established use of metformin. Giving the model a source to answer from is
called **grounding**.

## Run it

1. Install [Ollama](https://ollama.com/download), then download the model (about 1.3 GB):

```powershell
ollama pull llama3.2:1b
```

2. From this folder:

```powershell
pip install -r requirements.txt
python chatbot.py
```

3. Ask something like `Does metformin have a boxed warning?` Type `exit` to stop.

It was built on a laptop with 8 GB RAM and no separate graphics card. Close other apps if it is slow.

## How it works

1. `data/drug_labels.json` holds 5 labels: metformin, atorvastatin, ibuprofen, amoxicillin, omeprazole.
2. `use_generic_names()` changes a few brand names to generic names (Advil → ibuprofen).
3. `find_labels()` picks every label whose drug name is in the question.
4. `ask()` sends the rules, the label text and the question to Llama 3.2 1B through Ollama.
5. The code, not the model, prints the source link.

## Known limits

- **It can still be wrong.** Rules lower the chance of invented answers but do not stop them.
- **Answers can be incomplete.** The model may leave out a use to keep the answer short.
- **Only two sections are saved:** Indications (uses) and Boxed Warning. "The label does not say"
  can mean "not in these two sections". For example, dosing is in the full label but not here.
- **No memory.** Name the drug in every question. "What is it used for?" will not work.
- **One label per drug.** Other makers' labels can differ. Brand products such as Advil have their
  own label. The omeprazole label here is for omeprazole **with sodium bicarbonate**.
- A source link shows which label was opened. It does not prove that the answer came from it.

Bugs we hit, and the fixes: [bugs/notes.md](bugs/notes.md)

## Data source and licence

Labels come from [DailyMed](https://dailymed.nlm.nih.gov/), run by the U.S. National Library of
Medicine, fetched on 19 Dec 2026 with our
[Containerised Drug Label Fetcher](../../cde-projects/containerised-drug-label-fetcher).

**Disclaimer:** For learning only. Not medical advice. Always read the full, current label and ask
a doctor or pharmacist.
