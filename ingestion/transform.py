import pandas as pd
from extract import download_db

df = download_db()

def transformed_db():
    return df.rename(columns={"New housing price indexes": "idx_type"})