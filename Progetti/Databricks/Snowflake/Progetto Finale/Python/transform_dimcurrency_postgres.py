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


def normalize_strings(df):
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str).str.strip()
    return df


def convert_types(df):
    if "currency_id" in df.columns:
        df["currency_id"] = df["currency_id"].astype(int)
    return df


def validate(df):
    if "currency_code" in df.columns:
        df = df[df["currency_code"].str.len() > 0]
    if "currency_name" in df.columns:
        df = df[df["currency_name"].str.len() > 0]
    return df


def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_dim_currencypostgres(df):
    df = clean_column_names(df)
    df = normalize_strings(df)
    df = convert_types(df)
    df = validate(df)
    df = add_metadata(df, "POSTGRES")
    return df
