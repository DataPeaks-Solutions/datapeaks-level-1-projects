"""Containerised Drug Label Fetcher - DataPeaks Series 9, CDE Level 1.

Fetches the current FDA label for a few common drugs from the DailyMed API,
pulls out two sections (Indications, Boxed Warning) and saves JSON + CSV.
Runs the same way on any computer because it runs inside a Docker container.
"""
import csv
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import requests

BASE = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
LABEL_PAGE = "https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid="
HL7 = "{urn:hl7-org:v3}"
SECTION_CODES = {"34067-9": "indications", "34066-1": "boxed_warning"}
RX_LABEL = "34391-3"  # document type code: human prescription drug label

DRUGS = ["metformin", "atorvastatin", "ibuprofen", "amoxicillin", "omeprazole"]
OUT_DIR = os.environ.get("OUTPUT_DIR", "data")
HEADERS = {"User-Agent": "DataPeaks-Series9-CDE-L1 (education project)"}


def get(url, params=None, tries=3):
    """GET with a timeout and a few retries."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=30)
            r.raise_for_status()
            return r
        except requests.RequestException as err:
            print(f"  attempt {attempt}/{tries} failed: {err}")
            if attempt == tries:
                raise
            time.sleep(2 * attempt)


def label_type(xml_text):
    """Document type code of a label (prescription, OTC, ...)."""
    code = ET.fromstring(xml_text).find(f"{HL7}code")
    return code.get("code") if code is not None else None


def find_label(drug):
    """Return (metadata, xml) of the first PRESCRIPTION label whose title
    starts with the drug name. Skips OTC labels and combination products."""
    r = get(f"{BASE}/spls.json", params={"drug_name": drug, "pagesize": 15})
    for meta in r.json().get("data", []):
        if not (meta.get("title") or "").lower().startswith(drug.lower()):
            continue  # e.g. "AMLODIPINE AND ATORVASTATIN"
        xml = get(f"{BASE}/spls/{meta.get('setid')}.xml").text
        if label_type(xml) == RX_LABEL:
            return meta, xml
        time.sleep(0.5)
    return None, None


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_sections(xml_text):
    """Pull the Indications and Boxed Warning text out of an SPL label."""
    root = ET.fromstring(xml_text)
    found = {name: "" for name in SECTION_CODES.values()}
    for section in root.iter(f"{HL7}section"):
        code = section.find(f"{HL7}code")
        name = SECTION_CODES.get(code.get("code")) if code is not None else None
        if name and not found[name]:
            found[name] = clean(" ".join(section.itertext()))
    return found


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    records = []

    for drug in DRUGS:
        print(f"Fetching label for {drug} ...")
        meta, xml = find_label(drug)
        if not meta:
            print(f"  no prescription label found for {drug}, skipping")
            continue
        setid = meta.get("setid")
        sections = parse_sections(xml)
        records.append({
            "drug_query": drug,
            "setid": setid,
            "title": meta.get("title"),
            "published_date": meta.get("published_date"),
            "spl_version": meta.get("spl_version"),
            "has_boxed_warning": bool(sections["boxed_warning"]),
            "indications": sections["indications"],
            "boxed_warning": sections["boxed_warning"],
            "label_url": LABEL_PAGE + str(setid),
            "fetched_at_utc": fetched_at,
        })
        time.sleep(1)  # be polite to a public API

    if not records:
        sys.exit("No labels fetched - check your internet connection.")

    json_path = os.path.join(OUT_DIR, "drug_labels.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    csv_path = os.path.join(OUT_DIR, "drug_labels.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["drug", "published_date", "has_boxed_warning",
                    "indications_preview", "label_url"])
        for r in records:
            w.writerow([r["drug_query"], r["published_date"],
                        r["has_boxed_warning"], r["indications"][:200],
                        r["label_url"]])

    print(f"\nSaved {len(records)} labels to {json_path} and {csv_path}")
    for r in records:
        flag = "BOXED WARNING" if r["has_boxed_warning"] else "no boxed warning"
        print(f"  {r['drug_query']:<14} {r['published_date']:<14} {flag}")


if __name__ == "__main__":
    main()
