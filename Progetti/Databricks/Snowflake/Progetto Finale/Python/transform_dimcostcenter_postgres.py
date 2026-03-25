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
    - conversione a stringa
    """
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str).str.strip()
    return df


def convert_types(df):
    """
    Converte i tipi più comuni:
    - cost_center_id → int
    """
    if "cost_center_id" in df.columns:
        df["cost_center_id"] = df["cost_center_id"].astype(int)

    return df


def validate(df):
    """
    Validazioni base:
    - cost_center_id non deve essere nullo
    - cost_center_name non deve essere vuoto
    """
    if "cost_center_id" in df.columns:
        df = df[df["cost_center_id"].notnull()]

    if "cost_center_name" in df.columns:
        df = df[df["cost_center_name"].str.len() > 0]

    return df


def add_metadata(df, source_system):
    """
    Aggiunge colonne tecniche per tracciamento ETL
    """
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_dim_costcenterpostgres(df):
    """
    Pipeline completa di trasformazione per DimCostCenter (PostgreSQL)
    """
    df = clean_column_names(df)
    df = normalize_strings(df)
    df = convert_types(df)
    df = validate(df)
    df = add_metadata(df, "POSTGRES")

    return df
