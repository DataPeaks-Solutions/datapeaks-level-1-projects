import json
import requests
import ollama

API_URL = "https://clinicaltrials.gov/api/v2/studies"


def search_trials(condition, city, country="India"):
    params = {
        "query.cond": condition,
        "query.locn": city,
        "filter.overallStatus": "RECRUITING",
        "countTotal": "true",
        "pageSize": 20,
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    trials = []
    for study in response.json()["studies"]:
        info = study["protocolSection"]
        places = info.get("contactsLocationsModule", {}).get("locations", [])
        countries = {
            p.get("country", "") for p in places
            if city.lower() in p.get("city", "").lower()
        }
        if country not in countries:
            continue
        title = info["identificationModule"]["briefTitle"]
        text = title.lower()
        if "without " + condition.lower() in text and "with or without" not in text:
            continue
        trials.append({
            "id": info["identificationModule"]["nctId"],
            "title": title,
            "countries": sorted(countries),
        })
    return trials

MODEL = "llama3.2:3b"

TOOLS = [{
    "type": "function",
    "function": {
        "name": "search_trials",
        "description": "Find clinical trials recruiting now for a condition in a city.",
        "parameters": {
            "type": "object",
            "properties": {
                "condition": {"type": "string", "description": "Disease, e.g. asthma"},
                "city": {"type": "string", "description": "City name only"},
            },
            "required": ["condition", "city"],
        },
    },
}]

question = input("Your question: ")
messages = [{"role": "user", "content": question}]
response = ollama.chat(model=MODEL, messages=messages, tools=TOOLS,
                       options={"temperature": 0})
messages.append(response.message)
trails = []

for call in response.message.tool_calls or []:
    args = call.function.arguments
    print("Model asked for:", call.function.name, args)
    trials = search_trials(args["condition"], args["city"])
    print("Trials found:", len(trials))
    messages.append({
        "role": "tool",
        "tool_name": call.function.name,
        "content": json.dumps(trials),
    })

if not trials:
    print("No matching recruiting trials found. Try a nearby city.")
    raise SystemExit
final = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
print(final.message.content)
print("\nOfficial pages, check the entry rules with a doctor:")
for trial in trials:
    print("https://clinicaltrials.gov/study/" + trial["id"])