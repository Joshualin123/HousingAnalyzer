# database structures:
from sqlalchemy import create_engine, text
import pandas as pd
from transform import transformed_db
import os
from dotenv import load_dotenv
from prefect import flow

load_dotenv()  # loads .env into os.environ

db_url = os.environ["DATABASE_URL"]
engine = create_engine(db_url)

print("starting load.py...")

@flow
def load_db():
    dfs = transformed_db()

    for pid, data in dfs.items():
        
        df = data["df"]
        name = data["name"]

        print("Loading table ", name)

        df.to_sql(
            name=name, 
            con=engine, 
            if_exists="replace", 
            index=False,
            chunksize=10000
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