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
    if "rate_date" in df.columns:
        df["rate_date"] = pd.to_datetime(df["rate_date"], errors="coerce")

    if "exchange_rate" in df.columns:
        df["exchange_rate"] = df["exchange_rate"].astype(float)

    return df


def normalize_strings(df):
    for col in ["from_currency", "to_currency"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
    return df


def validate(df):
    df = df[df["rate_date"].notnull()]
    df = df[df["exchange_rate"] > 0]
    df = df[df["from_currency"].str.len() > 0]
    df = df[df["to_currency"].str.len() > 0]
    return df


def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_fxratespostgres(df):
    df = clean_column_names(df)
    df = convert_types(df)
    df = normalize_strings(df)
    df = validate(df)
    df = add_metadata(df, "POSTGRES")
    return df
