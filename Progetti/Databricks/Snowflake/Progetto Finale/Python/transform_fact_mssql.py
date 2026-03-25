import pandas as pd
from datetime import datetime

def transform_fact_mssql(df):
    # Normalizza i nomi delle colonne
    df.columns = df.columns.str.lower()

    # Conversione amount
    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Metadata
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = "SQLSERVER"

    return df
