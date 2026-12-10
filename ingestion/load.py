# database structures:
from sqlalchemy import create_engine, text
import pandas as pd
from transform import transformed_db

df = transformed_db()

engine = create_engine('sqlite://', echo=False)

df.to_sql(name="housing", con=engine, if_exists="replace")

#display database data
with engine.connect() as conn:
    df = pd.read_sql(
        text("SELECT * FROM housing LIMIT 10"),
        conn
    )

    print(df.to_string(index=False))