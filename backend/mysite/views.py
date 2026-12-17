from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
import json
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

def test(request):
    return JsonResponse({"message:": "test"})

@ensure_csrf_cookie
def get_csrf(request):
    return JsonResponse({"message": "CSRF cookie set"})

@require_GET
def get_housing_geo(request):
    db_url = os.environ["DATABASE_URL"]
    engine = create_engine(db_url)

    # pandas dataframe
    # temp: just graphing idxs for Winnipeg, hous & land
    df = pd.read_sql(
        """
        SELECT DISTINCT "GEO" FROM housing_price_index
        """,
        engine
    )

    housing_idx_geo = df["GEO"].tolist()

    return JsonResponse({"housingIdxGeoList": housing_idx_geo}, status=200)

@require_POST
def get_housing(request):

    db_url = os.environ["DATABASE_URL"]
    engine = create_engine(db_url)

    geo = json.loads(request.body)["geo"]
    idx_type = 'Total (house and land)'

    with engine.begin() as conn:
        # pandas dataframe
        df = pd.read_sql(
            text(
                """
                SELECT * FROM housing_price_index
                WHERE idx_type = :idx_type and "GEO" = :geo
                """
            ),
            con=conn,
            params={
                "geo": geo,
                "idx_type": idx_type
            }
        )

    geo = geo 
    dates = df["REF_DATE"].to_numpy().tolist()
    idx = df["VALUE"].to_numpy().tolist()

    #all the datasets operate on different time increments
    #process all data points so every point is on same time period
    #fill points with N/A data with null

    #also need to consider the geography of rows

    return JsonResponse({
            "geo": geo, 
            "dates": dates, 
            "indexes": idx
        }, status=200)
