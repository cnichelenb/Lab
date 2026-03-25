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
    # FxDateKey → int
    if "fxdatekey" in df.columns:
        df["fxdatekey"] = df["fxdatekey"].astype(int)

    # FxDate → datetime
    if "fxdate" in df.columns:
        df["fxdate"] = pd.to_datetime(df["fxdate"], errors="coerce")

    # FxRate → float
    if "fxrate" in df.columns:
        df["fxrate"] = df["fxrate"].astype(float)

    return df


def normalize_strings(df):
    for col in ["fromcurrency", "tocurrency"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
    return df


def validate(df):
    # FxDate must be valid
    if "fxdate" in df.columns:
        df = df[df["fxdate"].notnull()]

    # FxRate must be > 0
    if "fxrate" in df.columns:
        df = df[df["fxrate"] > 0]

    # Currency codes must not be empty
    if "fromcurrency" in df.columns:
        df = df[df["fromcurrency"].str.len() > 0]

    if "tocurrency" in df.columns:
        df = df[df["tocurrency"].str.len() > 0]

    return df


def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_fxratesmssql(df):
    df = clean_column_names(df)
    df = convert_types(df)
    df = normalize_strings(df)
    df = validate(df)
    df = add_metadata(df, "SQLSERVER")
    return df
