# database structures:
from sqlalchemy import create_engine, text
import pandas as pd
from transform import transformed_db
import os
from dotenv import load_dotenv
from prefect import flow

load_dotenv()  # loads .env into os.environ

@flow
def load_db():
    
    print("starting load.py...")

    db_url = os.environ["DATABASE_URL"]
    engine = create_engine(db_url)

    dfs = transformed_db()

    for pid, data in dfs.items():
        
        df = data["df"]
        name = data["name"]

        print(f"Dataset: {name}")
        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")
        print(f"Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        print(df.dtypes)

        with engine.begin() as conn:
            df.to_sql(
                name=name, 
                con=conn, 
                if_exists="replace", 
                index=False,
                chunksize=1000
            )

        #display database data
        with engine.connect() as conn:
            df_text = pd.read_sql(
                text(f'SELECT * FROM "{name}" LIMIT 5'),
                conn
            )

            print(df_text.to_string(index=False))

if __name__ == "__main__":
    load_db()