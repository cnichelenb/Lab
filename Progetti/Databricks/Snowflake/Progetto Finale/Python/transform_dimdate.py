import pandas as pd
from datetime import datetime

def clean_column_names(df):
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    return df


def convert_types(df):
    """
    Converte i tipi più comuni:
    - date_key → int
    - full_date → datetime
    """
    if "date_key" in df.columns:
        df["date_key"] = df["date_key"].astype(int)

    if "full_date" in df.columns:
        df["full_date"] = pd.to_datetime(df["full_date"], errors="coerce")

    return df


def validate(df):
    """
    Validazioni base:
    - date_key non nullo
    - full_date valida
    """
    if "date_key" in df.columns:
        df = df[df["date_key"].notnull()]

    if "full_date" in df.columns:
        df = df[df["full_date"].notnull()]

    return df


def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_dim_date(df, source_system):
    df = clean_column_names(df)
    df = convert_types(df)
    df = validate(df)
    df = add_metadata(df, source_system)
    return df
