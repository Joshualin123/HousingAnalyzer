import pandas as pd
from extract import download_db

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

            dfs[pid] = df

        if pid == "34100066": 
            dfs[pid]["name"] = "building_permit"

        if pid == "34100156":
            dfs[pid]["name"] = "housing_start"
            
        if pid == "17100009":
            dfs[pid]["name"] = "population_estimate"

        if pid == "34100145":
            dfs[pid]["name"] = "mortgage_rate"

        if pid == "14100287":
            dfs[pid]["name"] = "average_rent"

        if pid == "34100133":
            dfs[pid]["name"] = "labour_force"

        if pid == "98100061":
            dfs[pid]["name"] = "household_income"

    return dfs