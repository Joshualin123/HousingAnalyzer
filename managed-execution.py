from prefect import flow

# Packages the managed worker installs before the flow runs.
DEPS = [
    "pandas==3.1.2",
    "requests==2.34.2",
    "python-dotenv==1.2.4",
    "SQLAlchemy==2.1.10",
    "psycopg[binary]==3.3.10",
    "prefect-aws",
]

if __name__ == "__main__":
    flow.from_source(
        source="https://github.com/Joshualin123/HousingAnalyzer.git",
        entrypoint="load.py:load_db",
    ).deploy(
        name="HousingAnalyzer",
        work_pool_name="my-managed-pool",
        job_variables={"pip_packages": DEPS},
    )
