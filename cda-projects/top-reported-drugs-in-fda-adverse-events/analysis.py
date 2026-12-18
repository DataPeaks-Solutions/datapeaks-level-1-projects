import os
import re
import pandas as pd
import plotly.express as px

os.makedirs("outputs", exist_ok=True)

raw = pd.read_csv("data/top_drugs_2024.csv")
reactions = pd.read_csv("data/top_reactions_2024.csv").head(10)


def clean_name(name):
    name = str(name).upper()
    name = re.sub(r"\b\d+(\.\d+)?\s*(MG|MCG|G|ML|IU|%)\b", "", name)
    return re.sub(r"\s+", " ", name).strip()


clean = raw.copy()
clean["term"] = clean["term"].apply(clean_name)
clean = clean.groupby("term", as_index=False)["count"].sum()

raw_top = raw.head(10)
clean_top = clean.sort_values("count", ascending=False).head(10)


def bar(df, title, path):
    fig = px.bar(
        df.sort_values("count"),
        x="count",
        y="term",
        orientation="h",
        title=title,
        labels={"count": "Reports", "term": ""},
        color_discrete_sequence=["#00e5ff"],
    )
    fig.update_layout(
        paper_bgcolor="#020d1a",
        plot_bgcolor="#020d1a",
        font_color="white",
    )
    fig.write_html(path + ".html")
    try:
        fig.write_image(path + ".png", width=1080, height=1080)
    except Exception as e:
        print("PNG export skipped:", e)


bar(raw_top, "BEFORE: raw drug names, 2024", "outputs/drugs_before")
bar(clean_top, "AFTER: cleaned drug names, 2024", "outputs/drugs_after")
bar(reactions, "Top 10 reactions reported, 2024", "outputs/top_reactions")

print(clean_top)