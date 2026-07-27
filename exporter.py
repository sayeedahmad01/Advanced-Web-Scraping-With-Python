import os
import pandas as pd

OUTPUT_DIR = "data/processed"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_csv(data):
    df = pd.DataFrame(data)
    df.to_csv(
        os.path.join(OUTPUT_DIR, "microsoft_about.csv"),
        index=False
    )


def save_excel(data):
    df = pd.DataFrame(data)
    df.to_excel(
        os.path.join(OUTPUT_DIR, "microsoft_about.xlsx"),
        index=False
    ) 