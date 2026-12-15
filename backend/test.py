
import unittest
from unittest.mock import MagicMock, Mock, patch
import requests
import zipfile
import io
import pandas as pd

from extract import download_db


def create_zip(self, filename="data.csv", content="REF_DATE,VALUE\n2025-01,100\n"):
    """Create a fake ZIP file containing a CSV."""
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(filename, content)

    return buffer.getvalue()

def create_response(self, content=None, download_url=None):
    """Create a mocked requests response."""
    response = Mock()
    response.raise_for_status.return_value = None
    response.content = content

    if download_url:
        response.json.return_value = {"object": download_url}

    return response

@patch("extract.requests.get")
def test_valid_download(self, mock_get):

    # Arrange
    zip_content = self.create_zip()

    responses = []

    for pid in ["18100205", "34100156", "17100009",
                "34100145", "34100133", "98100061"]:

        responses.append(
            self.create_response(download_url=f"https://fake.com/{pid}.zip")
        )

        responses.append(
            self.create_response(content=zip_content)
        )

    mock_get.side_effect = responses

    # Act
    result = download_db()

    # Assert
    self.assertEqual(len(result), 6)

    for pid, table in result.items():
        self.assertIn(pid, result)
        self.assertIsInstance(table["df"], pd.DataFrame)
        self.assertEqual(
            list(table["df"].columns),
            ["REF_DATE", "VALUE"]
        )

    self.assertEqual(mock_get.call_count, 12)

@patch("extract.requests.get")
def test_metadata_request_failure(self, mock_get):

    # Arrange
    mock_get.side_effect = requests.HTTPError("404 Not Found")

    # Act / Assert
    with self.assertRaises(requests.HTTPError):
        download_db()

@patch("extract.requests.get")
def test_download_request_failure(self, mock_get):

    # Arrange
    metadata_response = self.create_response(
        download_url="https://fake.com/data.zip"
    )

    failed_response = self.create_response()
    failed_response.raise_for_status.side_effect = requests.HTTPError(
        "Download failed"
    )

    mock_get.side_effect = [metadata_response, failed_response]

    # Act / Assert
    with self.assertRaises(requests.HTTPError):
        download_db()

@patch("extract.requests.get")
def test_zip_without_csv(self, mock_get):

    # Arrange
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("readme.txt", "No CSV here")

    metadata_response = self.create_response(
        download_url="https://fake.com/data.zip"
    )

    download_response = self.create_response(
        content=buffer.getvalue()
    )

    mock_get.side_effect = [metadata_response, download_response]

    # Act / Assert
    with self.assertRaises(StopIteration):
        download_db()

@patch("extract.requests.get")
def test_invalid_zip(self, mock_get):

    # Arrange
    metadata_response = self.create_response(
        download_url="https://fake.com/data.zip"
    )

    download_response = self.create_response(
        content=b"this is not a zip file"
    )

    mock_get.side_effect = [metadata_response, download_response]

    # Act / Assert
    with self.assertRaises(zipfile.BadZipFile):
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
                "UOM_ID", "SYMBOL", "DGUID", "COORDINATE"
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

@patch("load.transform_db")
@patch("load.create_engine")
@patch("load.pd.DataFrame.to_sql")
@patch("load.pd.read_sql")
def test_valid_load(
    mock_read_sql,
    mock_to_sql,
    mock_create_engine,
    mock_download,
    mock_engine,
    mock_df
):

    # Arrange
    mock_download.return_value = mock_transformed_dfs()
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


if __name__ == "__main__":
    unittest.main()