import pandas as pd
from datetime import datetime

def transform_fact_generic(df, source_system, dim_account, dim_costcenter, dim_currency):

    # Normalizza i nomi delle colonne
    df.columns = df.columns.str.lower()

    # 1) Convert date → datekey
    if "trandate" in df.columns:
        df["trandate"] = pd.to_datetime(df["trandate"], errors="coerce")
        df["datekey"] = df["trandate"].dt.strftime("%Y%m%d").astype(int)

    # 2) Map accountcode → accountid
    if "accountcode" in df.columns:
        df = df.merge(
            dim_account[["accountcode", "accountid"]],
            how="left",
            left_on="accountcode",
            right_on="accountcode"
        )

    # 3) Map costcentercode → costcenterid
    if "costcentercode" in df.columns:
        df = df.merge(
            dim_costcenter[["costcentercode", "costcenterid"]],
            how="left",
            left_on="costcentercode",
            right_on="costcentercode"
        )

    # 4) Map currencycode → currencyid
    if "currencycode" in df.columns:
        df = df.merge(
            dim_currency[["currencycode", "currencyid"]],
            how="left",
            left_on="currencycode",
            right_on="currencycode"
        )

    # 5) Convert amount
    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # 6) Metadata
    df["etl_load_timestamp"] = datetime.now()
    df["source_system"] = source_system

    return df
