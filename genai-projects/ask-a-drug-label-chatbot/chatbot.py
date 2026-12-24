import json
import ollama 
from pathlib import Path

LABELS_FILE = Path("data/drug_labels.json")

labels = json.loads(LABELS_FILE.read_text(encoding="utf-8"))

print ("Labels loaded:", len(labels))
for label in labels:
    print("_", label["drug_query"], "|", len(label["indications"].split()), "words")

BRANDS = {
    "advil": "ibuprofen",
    "motrin": "ibuprofen",
    "brufen": "ibuprofen",
    "glucophage": "metformin",
    "lipitor": "atorvastatin",
}


def use_generic_names(question):
    text = question.lower()
    for brand, generic in BRANDS.items():
        text = text.replace(brand, generic)
    return text


def find_labels(question):
    found = []
    for label in labels:
        if label["drug_query"] in question.lower():
            found.append(label)
    return found

rules = (
    "You answer questions about one drug label. "
    "Use only the label text given to you. "
    "If the answer is not in the label text, say: The label does not say. "
    "Answer in one or two short sentences."
)


def ask(label, question):
    label_text = (
        "INDICATIONS: " + label["indications"]
        + "\n\nBOXED WARNING: " + (label["boxed_warning"] or "None listed")
    )
    response = ollama.chat(
        model="llama3.2:1b",
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": label_text + "\n\nQUESTION: " + question},
        ],
        options={"temperature": 0},
    )
    return response["message"]["content"]

print("Ask me about a drug label. Type exit to stop.")

while True:
    question = input("\nYou: ").strip()
    if question.lower() == "exit":
        break

    question = use_generic_names(question)
    print("Model sees:", question)
    found = find_labels(question) 
    if not found:
        names = ", ".join(item["drug_query"] for item in labels)
        print("Bot: I only have labels for:", names)
        continue

    for label in found:
        print("\nReading the", label["drug_query"], "label...")
        print("Bot:", ask(label, question))
        print("Source:", label["label_url"])
        print("Sections read: uses and boxed warning only")