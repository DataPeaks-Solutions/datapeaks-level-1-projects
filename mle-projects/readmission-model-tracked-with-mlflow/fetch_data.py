import zipfile
from pathlib import Path

import requests

URL = ("https://raw.githubusercontent.com/synthetichealth/synthea-sample-data/"
       "e240c9e3b0c50f96e93972ed9ec7d6b3f983c68a/downloads/10k_synthea_covid19_csv.zip")

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
ZIP_PATH = ROOT / "data" / "synthea_10k.zip"

RAW.mkdir(parents=True, exist_ok=True)

if zipfile.is_zipfile(ZIP_PATH):
    print("Zip already downloaded, skipping.")
else:
    print("Downloading about 57 MB...")
    with requests.get(URL, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(ZIP_PATH, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)

TABLES = ["patients.csv", "encounters.csv", "conditions.csv"]

with zipfile.ZipFile(ZIP_PATH) as z:
    for table in TABLES:
        content = z.read("10k_synthea_covid19_csv/" + table)
        (RAW / table).write_bytes(content)
        print("Saved", table)

print("Done.")