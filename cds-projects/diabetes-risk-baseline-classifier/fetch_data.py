import pandas as pd
from ucimlrepo import fetch_ucirepo

print("Downloading CDC Diabetes Health Indicators (BRFSS)...")
ds = fetch_ucirepo(id=891)

df = pd.concat([ds.data.targets, ds.data.features], axis=1)
print("Rows, columns:", df.shape)

df.to_csv("data/diabetes_binary.csv", index=False)
print("Saved data/diabetes_binary.csv")