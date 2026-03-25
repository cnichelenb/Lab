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
    for col in ["vendorcode", "vendorname", "country", "vatnumber", "status"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df

def validate(df):
    df = df[df["vendorcode"].str.len() > 0]
    df = df[df["vendorname"].str.len() > 0]
    return df

def add_metadata(df, source_system):
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system
    return df

def transform_dim_vendor(df, source_system):
    df = clean_column_names(df)
    df = normalize_strings(df)
    df = validate(df)
    df = add_metadata(df, source_system)
    return df
