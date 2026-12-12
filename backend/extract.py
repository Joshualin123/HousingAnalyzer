import requests
import zipfile
import io
import pandas as pd

def download_db():
    url = "https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/18100205/en"

    # Get download URL
    response = requests.get(url)
    response.raise_for_status()

    download_url = response.json()["object"]

    # Download ZIP file
    zip_response = requests.get(download_url)
    zip_response.raise_for_status()

    # Open ZIP file in memory
    with zipfile.ZipFile(io.BytesIO(zip_response.content)) as archive:

        # Find CSV file
        csv_file = next(
            name for name in archive.namelist()
            if name.endswith(".csv")
        )

        # Read CSV into pandas
        with archive.open(csv_file) as file:
            df = pd.read_csv(file)

    return df