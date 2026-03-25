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
    date_cols = ["postingdate", "accountingdate"]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    numeric_cols = ["amount", "amountlocal", "amountreporting"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def normalize_strings(df):
    for col in ["transactionnumber", "documentnumber", "description"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


def validate(df):
    # Amount must exist
    if "amount" in df.columns:
        df = df[df["amount"].notnull()]

    # PostingDate must be valid
    if "postingdate" in df.columns:
        df = df[df["postingdate"].notnull()]

    return df


def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df


def transform_facttransaction(df, source_system):
    df = clean_column_names(df)
    df = convert_types(df)
    df = normalize_strings(df)
    df = validate(df)
    df = add_metadata(df, source_system)
    return df
