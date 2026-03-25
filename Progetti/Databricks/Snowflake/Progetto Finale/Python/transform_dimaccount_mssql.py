import pandas as pd
from datetime import datetime

def clean_column_names(df):
    """
    Standardizza i nomi delle colonne:
    - minuscolo
    - underscore
    - rimozione spazi
    """
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    return df


def normalize_strings(df):
    """
    Normalizza tutte le colonne stringa:
    - rimozione spazi
    - uppercase
    """
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str).str.strip()
    return df


def convert_types(df):
    """
    Converte i tipi più comuni:
    - id → int
    - name → string
    """
    if "account_id" in df.columns:
        df["account_id"] = df["account_id"].astype(int)

    return df


def add_metadata(df, source_system):
    """
    Aggiunge colonne tecniche per tracciamento ETL
    """
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def validate(df):
    """
    Validazioni base:
    - account_id non deve essere nullo
    - account_name non deve essere vuoto
    """
    if "account_id" in df.columns:
        df = df[df["account_id"].notnull()]

    if "account_name" in df.columns:
        df = df[df["account_name"].str.len() > 0]

    return df


def transform_dim_accountmssql(df, source_system):
    print("=== MSSQL RAW ===")
    print(df)
    print(df.dtypes)

    """
    Pipeline completa di trasformazione per DimAccount
    """
    df = clean_column_names(df)
    df = normalize_strings(df)
    df = convert_types(df)
    df = validate(df)
    df = add_metadata(df, source_system)

    print("=== MSSQL DOPO TRANSFORM ===")
    print(df)
    print(df.dtypes)

    return df
