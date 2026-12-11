# database structures:
from sqlalchemy import create_engine, text
import pandas as pd
from transform import transformed_db
import os
from dotenv import load_dotenv

load_dotenv()  # loads .env into os.environ

db_url = os.environ["DATABASE_URL"]
engine = create_engine(db_url, echo=False)

def load_db():
    df = transformed_db()

    df.to_sql(
        name="housing", 
        con=engine, 
        if_exists="append", 
        index=false
    )

    #display database data
    with engine.connect() as conn:
        df_text = pd.read_sql(
            text("SELECT * FROM housing LIMIT 10"),
            conn
        )

        print(df_text.to_string(index=False))