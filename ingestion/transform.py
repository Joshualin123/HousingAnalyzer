import pandas as pd
from extract import download_db

# could use coordinates to create a table for indexing geo, idx_type to coords

def transformed_db():

    df = download_db()

    df = df.rename(columns={"New housing price indexes": "idx_type"})
    df = df.drop(columns={"VECTOR", "TERMINATED", "DECIMALS", "UOM", "UOM_ID", "SYMBOL", "DGUID"})
    df = df.dropna(subset=["VALUE"]) #drop NaN value rows
    df = df[df["STATUS"] != "E"] #drop inaccurate rows

    return df