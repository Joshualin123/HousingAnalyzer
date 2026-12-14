import requests
import zipfile
import io
import pandas as pd

def download_db():

    print("beginning extraction...")
    
    dfs = {}

    table_ids = [
        "18100205",
        #"34100066", #this one is 400mb(?)
        "34100156",
        "17100009",
        "34100145",
        #"14100287", #this one is 1.2gb unpacked
        "34100133",
        "98100061"
    ]

    for pid in table_ids:
        url = f"https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/{pid}/en"

        response = requests.get(url)
        response.raise_for_status()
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
                df = pd.read_csv(file, low_memory=False)
                print("reading ", pid, " into pandas...")
        
        dfs[pid] = {"df": df}
        print("table ", pid, " extracted")

    return dfs
