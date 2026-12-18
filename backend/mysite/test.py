import io
import json
import zipfile
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
import pytest
import requests

from extract import download_db
from load import load_db
from transform import transformed_db


def create_zip(filename="data.csv", content="REF_DATE,VALUE\n2025-01,100\n"):
    """Create a fake ZIP file containing a CSV."""
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(filename, content)

    return buffer.getvalue()

def create_response(content=None, download_url=None):
    """Create a mocked requests response."""
    response = Mock()
    response.raise_for_status.return_value = None
    response.content = content

    if download_url:
        response.json.return_value = {"object": download_url}

    return response

@patch("extract.requests.get")
def test_valid_download(mock_get):

    # Arrange
    zip_content = create_zip()

    responses = []

    for pid in ["18100205", "34100156", "17100009",
                "34100145", "34100133"]:

        responses.append(
            create_response(download_url=f"https://fake.com/{pid}.zip")
        )

        responses.append(
            create_response(content=zip_content)
        )

    mock_get.side_effect = responses

    # Act
    result = download_db()

    # Assert
    assert len(result) == 5

    for pid, table in result.items():
        assert pid in result
        assert isinstance(table["df"], pd.DataFrame)
        assert list(table["df"].columns) == ["REF_DATE", "VALUE"]

    assert mock_get.call_count == 10

@patch("extract.requests.get")
def test_metadata_request_failure(mock_get):

    # Arrange
    mock_get.side_effect = requests.HTTPError("404 Not Found")

    # Act / Assert
    with pytest.raises(requests.HTTPError):
        download_db()

@patch("extract.requests.get")
def test_download_request_failure(mock_get):

    # Arrange
    metadata_response = create_response(
        download_url="https://fake.com/data.zip"
    )

    failed_response = create_response()
    failed_response.raise_for_status.side_effect = requests.HTTPError(
        "Download failed"
    )

    mock_get.side_effect = [metadata_response, failed_response]

    # Act / Assert
    with pytest.raises(requests.HTTPError):
        download_db()

@patch("extract.requests.get")
def test_zip_without_csv(mock_get):

    # Arrange
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("readme.txt", "No CSV here")

    metadata_response = create_response(
        download_url="https://fake.com/data.zip"
    )

    download_response = create_response(
        content=buffer.getvalue()
    )

    mock_get.side_effect = [metadata_response, download_response]

    # Act / Assert
    with pytest.raises(StopIteration):
        download_db()

@patch("extract.requests.get")
def test_invalid_zip(mock_get):

    # Arrange
    metadata_response = create_response(
        download_url="https://fake.com/data.zip"
    )

    download_response = create_response(
        content=b"this is not a zip file"
    )

    mock_get.side_effect = [metadata_response, download_response]

    # Act / Assert
    with pytest.raises(zipfile.BadZipFile):
        download_db()

@pytest.fixture
def mock_dfs():

    data = {
        "18100205": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01", "2026-02"],
                "New housing price indexes": ["Total", "House only"],
                "VECTOR": [1, 2],
                "TERMINATED": [0, 0],
                "UOM": ["Index", "Index"],
                "UOM_ID": [1, 1],
                "SYMBOL": [None, None],
                "DGUID": ["A", "B"],
                "COORDINATE": ["1.1.1.1", "1.1.1.2"],
                "SCALAR_FACTOR": ["index", "index"],
                "SCALAR_ID": [0, 0],
                "VALUE": [100.5, 105.2],
                "STATUS": ["", ""]
            })
        },

        "34100156": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "VECTOR": [1],
                "TERMINATED": [0],
                "UOM": ["Units"],
                "UOM_ID": [1],
                "SYMBOL": [None],
                "DGUID": ["A"],
                "COORDINATE": ["1.1.1.1"],
                "SCALAR_FACTOR": ["units"],
                "SCALAR_ID": [0],
                "VALUE": [100],
                "STATUS": [""]
            })
        },

        "17100009": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "DGUID": ["A"],
                "UOM_ID": [1],
                "UOM": ["Persons"],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "SCALAR_FACTOR": ["units"],
                "SCALAR_ID": [0],
                "VALUE": [1000],
                "STATUS": [""]
            })
        },

        "34100145": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "DGUID": ["A"],
                "UOM_ID": [1],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "SCALAR_FACTOR": ["units"],
                "SCALAR_ID": [0],
                "VALUE": [5.5],
                "STATUS": [""]
            })
        },

        "34100133": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026"],
                "DGUID": ["A"],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "SCALAR_FACTOR": ["dollars"],
                "SCALAR_ID": [0],
                "VALUE": [1500],
                "STATUS": [""]
            })
        }
    }

    return data


@patch("transform.download_db")
def test_valid_transform(mock_download, mock_dfs):

    # Arrange
    mock_download.return_value = mock_dfs

    # Act
    result = transformed_db()

    # Assert
    assert len(result) == 5

    expected_names = {
        "18100205": "housing_price_index",
        "34100156": "housing_start",
        "17100009": "population_estimate",
        "34100145": "mortgage_rate",
        "34100133": "average_rent"
    }

    for pid, expected_name in expected_names.items():

        assert result[pid]["name"] == expected_name

        df = result[pid]["df"]

        assert "VALUE" in df.columns
        assert "STATUS" in df.columns

        # All unnecessary columns should be removed
        assert not any(
            col in df.columns
            for col in [
                "VECTOR", "TERMINATED", "UOM",
                "UOM_ID", "SYMBOL", "DGUID", "COORDINATE",
                "SCALAR_FACTOR", "SCALAR_ID"
            ]
        )

        # All rows should have valid values
        assert df["VALUE"].notna().all()
        assert (df["STATUS"] != "E").all()

    # Housing price index column should be renamed
    assert "idx_type" in result["18100205"]["df"].columns
    assert "New housing price indexes" not in result["18100205"]["df"].columns

    mock_download.assert_called_once_with()

@pytest.fixture
def mock_transformed_dfs():

    data = {
        "18100205": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01", "2026-02"],
                "New housing price indexes": ["Total", "House only"],
                "VECTOR": [1, 2],
                "TERMINATED": [0, 0],
                "UOM": ["Index", "Index"],
                "UOM_ID": [1, 1],
                "SYMBOL": [None, None],
                "DGUID": ["A", "B"],
                "VALUE": [100.5, 105.2],
                "STATUS": ["", ""]
            }),
            "name": "housing_price_index"
        },

        "34100156": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "VECTOR": [1],
                "TERMINATED": [0],
                "UOM": ["Units"],
                "UOM_ID": [1],
                "SYMBOL": [None],
                "DGUID": ["A"],
                "VALUE": [100],
                "STATUS": [""]
            }),
            "name": "housing_start"
        },

        "17100009": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "DGUID": ["A"],
                "UOM_ID": [1],
                "UOM": ["Persons"],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "VALUE": [1000],
                "STATUS": [""]
            }),
            "name": "population_estimate"
        },

        "34100145": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026-01"],
                "DGUID": ["A"],
                "UOM_ID": [1],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "VALUE": [5.5],
                "STATUS": [""]
            }),
            "name": "mortgage_rate"
        },

        "34100133": {
            "df": pd.DataFrame({
                "REF_DATE": ["2026"],
                "DGUID": ["A"],
                "VECTOR": [1],
                "COORDINATE": [1],
                "SYMBOL": [None],
                "TERMINATED": [0],
                "VALUE": [1500],
                "STATUS": [""]
            }),
            "name": "average_rent"
        }
    }

    return data

@pytest.fixture
def mock_engine():
    engine = MagicMock()

    #need magicmock since engine is used with "with" statement
    engine.begin.return_value.__enter__.return_value = MagicMock()
    engine.connect.return_value.__enter__.return_value = MagicMock()

    return engine

@pytest.fixture
def mock_df():
    return pd.DataFrame({
        "REF_DATE": ["2026-01", "2026-02"],
        "VALUE": [100.5, 105.2]
    })

@patch("load.transformed_db")
@patch("load.create_engine")
@patch("load.pd.DataFrame.to_sql")
@patch("load.pd.read_sql")
def test_valid_load(
    mock_read_sql,
    mock_to_sql,
    mock_create_engine,
    mock_download,
    mock_engine,
    mock_df,
    mock_transformed_dfs
):

    # Arrange
    mock_download.return_value = mock_transformed_dfs
    mock_create_engine.return_value = mock_engine
    mock_read_sql.return_value = mock_df

    # Act
    load_db()

    # Assert
    mock_create_engine.assert_called_once()

    assert mock_engine.begin.call_count == 5
    assert mock_engine.connect.call_count == 5

    assert mock_to_sql.call_count == 5
    assert mock_read_sql.call_count == 5

def test_csrf(client):
    response = client.get("/get_csrf/")

    assert response.status_code == 200
    assert response.json()["message"] == "CSRF cookie set"

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_idx_geo(mock_read_sql, client):

    mock_read_sql.return_value = pd.DataFrame({
        "GEO": [
            "geo 1",
            "geo 2",
            "geo 3"
        ]
    }
    )

    response = client.get("/views/get_housing_idx_geo/")

    assert response.status_code == 200

    data = response.json()

    assert "geoList" in data

    assert data["geoList"] == [
            "geo 1",
            "geo 2",
            "geo 3"
        ]

    mock_read_sql.assert_called_once()

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_idx_type(mock_read_sql, client):

    mock_read_sql.return_value = pd.DataFrame({
        "idx_type": [
            "type 1",
            "type 2",
            "type 3"
        ]
    })

    response = client.get("/views/get_housing_idx_type/")

    data = response.json()

    assert response.status_code == 200

    assert data["typeList"] == [
        "type 1",
        "type 2",
        "type 3"
    ]

    mock_read_sql.assert_called_once()

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_idx(mock_read_sql, client):

    mock_read_sql.return_value = pd.DataFrame({
        "REF_DATE": [
            "1",
            "2",
            "3"
        ],
        "VALUE": [
            1,
            2,
            3
        ]
    })

    body = {
        "geo": "geo",
        "type": "type"
    }

    response = client.post(
        "/views/get_housing_idx/",
        data=json.dumps(body),
        content_type="application/json"
    )

    data = response.json()

    assert response.status_code == 200

    assert data["geo"] == "geo"

    assert data["dates"] == [
            "1",
            "2",
            "3"
        ]

    assert data["indexes"] == [
            1,
            2,
            3
        ]

    mock_read_sql.assert_called_once()

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_start_geo(mock_read_sql, client):

    mock_read_sql.return_value = pd.DataFrame({
        "GEO": [
            "geo1",
            "geo2",
            "geo3"
        ]
    })

    response = client.get("/views/get_housing_start_geo/")

    data = response.json()

    assert response.status_code == 200
    assert data["housingStartGeoList"] == [
            "geo1",
            "geo2",
            "geo3"
        ]

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_start_type(mock_read_sql, client):
    mock_read_sql.return_value = pd.DataFrame({
        "Type_of_unit": [
            "type1",
            "type2",
            "type3"
        ]
    })

    response = client.get("/views/get_housing_start_type/")

    data = response.json()

    assert response.status_code == 200

    assert data["housingStartTypeList"] == [
            "type1",
            "type2",
            "type3"
        ]

    mock_read_sql.assert_called_once()

@pytest.mark.django_db
@patch("mysite.views.pd.read_sql")
def test_housing_start(mock_read_sql, client):

    mock_read_sql.return_value = pd.DataFrame({
        "REF_DATE": [
            "date",
            "date2",
            "date3"
        ],
        "VALUE": [
            1,
            2,
            3
        ]
    })

    body = {
        "geo": "geo",
        "typeOfUnit": "type_of_unit"
    }

    response = client.post(
        "/views/get_housing_start/",
        data=json.dumps(body),
        content_type="application/json"
    )

    data = response.json()

    assert response.status_code == 200

    assert data["geo"] == "geo"

    assert data["dates"] == [
            "date",
            "date2",
            "date3"
        ]

    assert data["typeOfUnit"] == [
            1000,
            2000,
            3000
        ]

    mock_read_sql.assert_called_once()

if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
