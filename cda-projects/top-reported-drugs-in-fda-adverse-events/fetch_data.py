import requests
import pandas as pd

BASE = "https://api.fda.gov/drug/event.json"
DATES = "receivedate:[20240101+TO+20241231]"


def top_counts(field, limit=20):
    url = f"{BASE}?search={DATES}&count={field}&limit={limit}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return pd.DataFrame(r.json()["results"])


drugs = top_counts("patient.drug.openfda.generic_name.exact", limit=200)
reactions = top_counts("patient.reaction.reactionmeddrapt.exact", limit=200)

drugs.to_csv("data/top_drugs_2024.csv", index=False)
reactions.to_csv("data/top_reactions_2024.csv", index=False)

print(drugs.head(10))
print(reactions.head(10))