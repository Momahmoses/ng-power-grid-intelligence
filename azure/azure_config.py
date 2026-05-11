"""Azure config for Power Grid Intelligence."""
import os

AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
AZURE_SYNAPSE_ENDPOINT = os.getenv("AZURE_SYNAPSE_ENDPOINT", "")
AZURE_TIME_SERIES_ID = os.getenv("AZURE_TIME_SERIES_ID", "")
DATABRICKS_HOST = os.getenv("DATABRICKS_HOST", "")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "")


def get_synapse_connection_string() -> str:
    return f"Driver={{ODBC Driver 18 for SQL Server}};Server={AZURE_SYNAPSE_ENDPOINT};" \
           f"Database=power_grid_dw;Authentication=ActiveDirectoryIntegrated"
