from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
import json
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

db_url = os.environ["DATABASE_URL"]
engine = create_engine(
    db_url,
    pool_size=2,
    max_overflow=0,
    pool_timeout=30,
    pool_pre_ping=True
)

@ensure_csrf_cookie
def get_csrf(request):
    return JsonResponse({"message": "CSRF cookie set"})

@require_GET
def get_housing_idx_geo(request):

    # pandas dataframe
    # temp: just graphing idxs for Winnipeg, hous & land
    with engine.connect() as conn:
        df = pd.read_sql(
            """
            SELECT DISTINCT "GEO" FROM housing_price_index
            """,
            conn
        )

    housing_idx_geo = df["GEO"].tolist()

    return JsonResponse({"geoList": housing_idx_geo}, status=200)

@require_GET
def get_housing_idx_type(request):

    # pandas dataframe
    # temp: just graphing idxs for Winnipeg, hous & land
    with engine.connect() as conn:
        df = pd.read_sql(
            """
            SELECT DISTINCT "idx_type" FROM housing_price_index
            """,
            con=conn
        )

    housing_idx_type = df["idx_type"].tolist()

    return JsonResponse({"typeList": housing_idx_type}, status=200)

@require_POST
def get_housing_idx(request):

    geo = json.loads(request.body)["geo"]
    idx_type = json.loads(request.body)["type"]

    with engine.connect() as conn:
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
    #normalize all data to be percent diff instead

    #also need to consider the geography of rows

    return JsonResponse({
            "geo": geo, #dont think it needs geo anymore
            "dates": dates, 
            "indexes": idx
        }, status=200)

@require_GET
def get_housing_start_geo(request):

    # pandas dataframe
    with engine.connect() as conn:
        df = pd.read_sql(
            """
            SELECT DISTINCT "GEO" FROM housing_start
            """,
            engine
        )

    housing_start_geo = df["GEO"].tolist()

    return JsonResponse({"housingStartGeoList": housing_start_geo}, status=200)

@require_GET
def get_housing_start_type(request):

    # pandas dataframe
    with engine.connect() as conn:
        df = pd.read_sql(
            """
            SELECT DISTINCT "Type_of_unit" FROM housing_start
            """,
            engine
        )

    housing_start_type_of_unit = df["Type_of_unit"].tolist()

    return JsonResponse({"housingStartTypeList": housing_start_type_of_unit}, status=200)

@require_POST
def get_housing_start(request):

    geo = json.loads(request.body)["geo"]
    type_of_unit = json.loads(request.body)["typeOfUnit"]

    with engine.connect() as conn:
        # pandas dataframe
        df = pd.read_sql(
            text(
                """
                SELECT * FROM housing_start
                WHERE "Type_of_unit" = :type_of_unit and "GEO" = :geo
                """
            ),
            con=conn,
            params={
                "geo": geo,
                "type_of_unit": type_of_unit
            }
        )

    geo = geo 
    dates = df["REF_DATE"].to_numpy().tolist()
    type_of_unit = (df["VALUE"].to_numpy()*1000).tolist()

    #all the datasets operate on different time increments
    #process all data points so every point is on same time period
    #fill points with N/A data with null
    #normalize all data to be percent diff instead

    #also need to consider the geography of rows

    return JsonResponse({
            "geo": geo,
            "dates": dates,
            "typeOfUnit": type_of_unit
        }, status=200)