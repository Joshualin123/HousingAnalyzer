import pandas as pd
from extract import download_db

TABLE_NAMES = {
    "18100205": "housing_price_index",
    "34100066": "building_permit",
    "34100156": "housing_start",
    "17100009": "population_estimate",
    "34100145": "mortgage_rate",
    "14100287": "labour_force",
    "34100133": "average_rent",
    "98100061": "household_income",
}

def transformed_db():

    print("transforming data...")

    dfs = download_db()

    for pid, data in dfs.items():
        df = data["df"]

        if pid == "18100205":
            df = df.rename(columns={"New housing price indexes": "idx_type"})
            df = df.drop(columns={"VECTOR", "TERMINATED", "DECIMALS", "UOM", "UOM_ID", "SYMBOL", "DGUID"})
            df = df.dropna(subset=["VALUE"]) #drop NaN value rows
            df = df[df["STATUS"] != "E"] #drop inaccurate rows

        dfs[pid] = {"df": df, "name": TABLE_NAMES[pid]}

    return dfs
