import pandas as pd
from datetime import datetime, timezone

from extract_sqlserver import extract_table_sqlserver
from extract_oracle import extract_table_oracle
from extract_postgres import extract_table_postgres

from transform_dimaccount_mssql import transform_dim_accountmssql
from transform_dimaccount_oracle import transform_dim_accountoracle
from transform_dimaccount_postgres import transform_dim_accountpostgres

from transform_dimcostcenter_mssql import transform_dim_costcentermssql
from transform_dimcostcenter_oracle import transform_dim_costcenteroracle
from transform_dimcostcenter_postgres import transform_dim_costcenterpostgres   

from transform_dimdate import transform_dim_date

from transform_dimcurrency_mssql import transform_dim_currencymssql
from transform_dimcurrency_oracle import transform_dim_currencyoracle
from transform_dimcurrency_postgres import transform_dim_currencypostgres

from transform_fxrates_mssql import transform_fxratesmssql
from transform_fxrates_oracle import transform_fxratesoracle
from transform_fxrates_postgres import transform_fxratespostgres

from transform_dimvendor import transform_dim_vendor

from transform_fact_mssql import transform_fact_mssql
from transform_fact_generic import transform_fact_generic

from staging_loader import (
    load_stg_dimaccount,
    load_stg_dimcostcenter,
    load_stg_dimcurrency,
    load_stg_dimdate,
    load_stg_dimvendor,
    load_stg_fxrates,
    load_stg_facttransaction
)

from snowflake_library import get_snowflake_connection

import warnings
import logging

#from load_snowflake import load_into_snowflake

def normalize_dim_account(df):
    df.columns = df.columns.str.lower()
    if "accountkey" in df.columns:
        df = df.rename(columns={"accountkey": "accountid"})
    return df[["accountid", "accountcode"]]

def normalize_dim_costcenter(df):
    df.columns = df.columns.str.lower()
    if "costcenterkey" in df.columns:
        df = df.rename(columns={"costcenterkey": "costcenterid"})
    return df[["costcenterid", "costcentercode"]]

def normalize_dim_currency(df):
    df.columns = df.columns.str.lower()
    if "currencykey" in df.columns:
        df = df.rename(columns={"currencykey": "currencyid"})
    return df[["currencyid", "currencycode"]]

def dq_check_fact(df, source):
    log.info(f"--- DQ CHECK {source} ---")

    # 1) Controllo chiavi
    if "datekey" in df.columns:
        null_datekey = df["datekey"].isna().sum()
        log.info(f"datekey null: {null_datekey}")

    if "accountid" in df.columns:
        null_account = df["accountid"].isna().sum()
        log.info(f"accountid null: {null_account}")

    if "costcenterid" in df.columns:
        null_costcenter = df["costcenterid"].isna().sum()
        log.info(f"costcenterid null: {null_costcenter}")

    if "currencyid" in df.columns:
        null_currency = df["currencyid"].isna().sum()
        log.info(f"currencyid null: {null_currency}")

    # 2) Controllo amount
    if "amount" in df.columns:
        negative_amount = (df["amount"] < 0).sum()
        log.info(f"amount negativi: {negative_amount}")

    # 3) Righe totali
    log.info(f"Totale righe: {len(df)}")

def transform_dimaccount(df_raw_mssql, df_raw_oracle, df_raw_postgres):
    from datetime import datetime, timezone
    import pandas as pd

    log.info(">>> Trasformazione DimAccount")

    print("MSSQL columns:", df_raw_mssql.columns.tolist())
    print("ORACLE columns:", df_raw_oracle.columns.tolist())
    print("POSTGRES columns:", df_raw_postgres.columns.tolist())

    load_ts = datetime.now(timezone.utc)

    cols = ["ACCOUNT_ID", "ACCOUNT_CODE", "ACCOUNT_NAME", "ACCOUNT_TYPE", "SOURCE_SYSTEM", "LOAD_DATE"]

    # SQL SERVER
    if df_raw_mssql is not None and not df_raw_mssql.empty:
        df_mssql = pd.DataFrame({
            "ACCOUNT_ID":   df_raw_mssql["AccountKey"].astype("Int64"),
            "ACCOUNT_CODE": df_raw_mssql["AccountCode"].astype(str).str.strip(),
            "ACCOUNT_NAME": df_raw_mssql["AccountName"].astype(str).str.strip(),
            "ACCOUNT_TYPE": df_raw_mssql["AccountType"].astype(str).str.strip(),
            "SOURCE_SYSTEM": "SQLSERVER",
            "LOAD_DATE": load_ts
        })
    else:
        df_mssql = pd.DataFrame(columns=cols)

    # ORACLE
    if df_raw_oracle is not None and not df_raw_oracle.empty:
        df_oracle = pd.DataFrame({
            "ACCOUNT_ID":   pd.Series([None] * len(df_raw_oracle), dtype="Int64"),
            "ACCOUNT_CODE": df_raw_oracle["ACCOUNTCODE"].astype(str).str.strip(),
            "ACCOUNT_NAME": df_raw_oracle["ACCOUNTNAME"].astype(str).str.strip(),
            "ACCOUNT_TYPE": df_raw_oracle["ACCOUNTTYPE"].astype(str).str.strip(),
            "SOURCE_SYSTEM": "ORACLE",
            "LOAD_DATE": load_ts
        })
    else:
        df_oracle = pd.DataFrame(columns=cols)

    # POSTGRES
    if df_raw_postgres is not None and not df_raw_postgres.empty:
        df_postgres = pd.DataFrame({
            "ACCOUNT_ID":   pd.Series([None] * len(df_raw_postgres), dtype="Int64"),
            "ACCOUNT_CODE": df_raw_postgres["accountcode"].astype(str).str.strip(),
            "ACCOUNT_NAME": df_raw_postgres["accountname"].astype(str).str.strip(),
            "ACCOUNT_TYPE": df_raw_postgres["accounttype"].astype(str).str.strip(),
            "SOURCE_SYSTEM": "POSTGRES",
            "LOAD_DATE": load_ts
        })
    else:
        df_postgres = pd.DataFrame(columns=cols)

    df_final = pd.concat([df_mssql, df_oracle, df_postgres], ignore_index=True)
    df_final["LOAD_DATE"] = pd.to_datetime(df_final["LOAD_DATE"])

    return df_final

def transform_dimcostcenter(df_raw_mssql, df_raw_oracle, df_raw_postgres):
    """
    Normalizza e unifica i dati CostCenter provenienti da SQL Server, Oracle e PostgreSQL.
    Restituisce un DataFrame unico pronto per la STAGING.
    """

    # Timestamp unico per tutto il batch
    load_ts = datetime.now(timezone.utc)

    # Colonne standard della staging
    cols = ["COSTCENTER_ID", "COSTCENTER_CODE", "COSTCENTER_NAME", "SOURCE_SYSTEM", "LOAD_DATE"]

    # -----------------------------
    # SQL SERVER
    # -----------------------------
    if df_raw_mssql is not None and not df_raw_mssql.empty:
        df_mssql = pd.DataFrame({
            "COSTCENTER_ID":   df_raw_mssql["CostCenterKey"].astype("Int64"),
            "COSTCENTER_CODE": df_raw_mssql["CostCenterCode"].astype(str).str.strip(),
            "COSTCENTER_NAME": df_raw_mssql["CostCenterName"].astype(str).str.strip(),
            "SOURCE_SYSTEM":   "SQLSERVER",
            "LOAD_DATE":       load_ts
        })
    else:
        df_mssql = pd.DataFrame(columns=cols)

    # -----------------------------
    # ORACLE
    # -----------------------------
    if df_raw_oracle is not None and not df_raw_oracle.empty:
        df_oracle = pd.DataFrame({
            "COSTCENTER_ID":   df_raw_oracle["ID"].astype("Int64"),
            "COSTCENTER_CODE": df_raw_oracle["COSTCENTERCODE"].astype(str).str.strip(),
            "COSTCENTER_NAME": df_raw_oracle["COSTCENTERNAME"].astype(str).str.strip(),
            "SOURCE_SYSTEM":   "ORACLE",
            "LOAD_DATE":       load_ts
        })
    else:
        df_oracle = pd.DataFrame(columns=cols)

    # -----------------------------
    # POSTGRES
    # -----------------------------
    if df_raw_postgres is not None and not df_raw_postgres.empty:
        df_postgres = pd.DataFrame({
            "COSTCENTER_ID":   pd.Series([None] * len(df_raw_postgres), dtype="Int64"),
            "COSTCENTER_CODE": df_raw_postgres["costcentercode"].astype(str).str.strip(),
            "COSTCENTER_NAME": df_raw_postgres["costcentername"].astype(str).str.strip(),
            "SOURCE_SYSTEM":   "POSTGRES",
            "LOAD_DATE":       load_ts
        })
    else:
        df_postgres = pd.DataFrame(columns=cols)

    # -----------------------------
    # CONCATENAZIONE FINALE
    # -----------------------------
    df_final = pd.concat([df_mssql, df_oracle, df_postgres], ignore_index=True)

    # Assicuriamoci che LOAD_DATE sia datetime
    df_final["LOAD_DATE"] = pd.to_datetime(df_final["LOAD_DATE"])

    return df_final

def transform_dimcurrency(df_raw_mssql, df_raw_oracle, df_raw_postgres):
    import pandas as pd
    from datetime import datetime, timezone

    load_ts = datetime.now(timezone.utc)

    cols = ["CURRENCY_ID", "CURRENCY_CODE", "CURRENCY_NAME", "SOURCE_SYSTEM", "LOAD_DATE"]

    # -----------------------------
    # SQL SERVER
    # -----------------------------
    if df_raw_mssql is not None and not df_raw_mssql.empty:
        df_raw_mssql.columns = df_raw_mssql.columns.str.upper()

        df_mssql = pd.DataFrame({
            "CURRENCY_ID":   df_raw_mssql.get("CURRENCYID"),
            "CURRENCY_CODE": df_raw_mssql.get("CURRENCYCODE").astype(str).str.strip(),
            "CURRENCY_NAME": df_raw_mssql.get("CURRENCYNAME").astype(str).str.strip(),
            "SOURCE_SYSTEM": "SQLSERVER",
            "LOAD_DATE":     load_ts
        })
    else:
        df_mssql = pd.DataFrame(columns=cols)

    # -----------------------------
    # ORACLE
    # -----------------------------
    if df_raw_oracle is not None and not df_raw_oracle.empty:
        df_raw_oracle.columns = df_raw_oracle.columns.str.upper()

        df_oracle = pd.DataFrame({
            "CURRENCY_ID":   pd.Series([None] * len(df_raw_oracle), dtype="Int64"),
            "CURRENCY_CODE": df_raw_oracle.get("CURRENCYCODE").astype(str).str.strip(),
            "CURRENCY_NAME": df_raw_oracle.get("CURRENCYNAME").astype(str).str.strip(),
            "SOURCE_SYSTEM": "ORACLE",
            "LOAD_DATE":     load_ts
        })
    else:
        df_oracle = pd.DataFrame(columns=cols)

    # -----------------------------
    # POSTGRES
    # -----------------------------
    if df_raw_postgres is not None and not df_raw_postgres.empty:
        df_raw_postgres.columns = df_raw_postgres.columns.str.upper()

        df_postgres = pd.DataFrame({
            "CURRENCY_ID":   pd.Series([None] * len(df_raw_postgres), dtype="Int64"),
            "CURRENCY_CODE": df_raw_postgres.get("CURRENCYCODE").astype(str).str.strip(),
            "CURRENCY_NAME": df_raw_postgres.get("CURRENCYNAME").astype(str).str.strip(),
            "SOURCE_SYSTEM": "POSTGRES",
            "LOAD_DATE":     load_ts
        })
    else:
        df_postgres = pd.DataFrame(columns=cols)

    # -----------------------------
    # CONCATENAZIONE
    # -----------------------------
    df_final = pd.concat([df_mssql, df_oracle, df_postgres], ignore_index=True)

    return df_final

def transform_dimvendor(df_raw_mssql, df_raw_oracle, df_raw_postgres):
    import pandas as pd
    from datetime import datetime, timezone

    load_ts = datetime.now(timezone.utc)

    cols = [
        "VENDOR_ID", "VENDOR_CODE", "VENDOR_NAME",
        "COUNTRY", "VATNUMBER", "STATUS",
        "SOURCE_SYSTEM", "LOAD_DATE"
    ]

    # SQL SERVER
    if df_raw_mssql is not None and not df_raw_mssql.empty:
        df_raw_mssql.columns = df_raw_mssql.columns.str.upper()
        df_mssql = pd.DataFrame({
            "VENDOR_ID":   df_raw_mssql.get("VENDORID"),
            "VENDOR_CODE": df_raw_mssql.get("VENDORCODE").astype(str).str.strip(),
            "VENDOR_NAME": df_raw_mssql.get("VENDORNAME").astype(str).str.strip(),
            "COUNTRY":     df_raw_mssql.get("COUNTRY").astype(str).str.strip(),
            "VATNUMBER":   df_raw_mssql.get("VATNUMBER").astype(str).str.strip(),
            "STATUS":      df_raw_mssql.get("STATUS").fillna("ACTIVE").astype(str).str.strip(),
            "SOURCE_SYSTEM": "SQLSERVER",
            "LOAD_DATE":     load_ts
        })
    else:
        df_mssql = pd.DataFrame(columns=cols)

    # ORACLE
    if df_raw_oracle is not None and not df_raw_oracle.empty:
        df_raw_oracle.columns = df_raw_oracle.columns.str.upper()
        df_oracle = pd.DataFrame({
            "VENDOR_ID":   df_raw_oracle.get("VENDORID"),
            "VENDOR_CODE": df_raw_oracle.get("VENDORCODE").astype(str).str.strip(),
            "VENDOR_NAME": df_raw_oracle.get("VENDORNAME").astype(str).str.strip(),
            "COUNTRY":     df_raw_oracle.get("COUNTRY").astype(str).str.strip(),
            "VATNUMBER":   df_raw_oracle.get("VATNUMBER").astype(str).str.strip(),
            "STATUS":      df_raw_oracle.get("STATUS").fillna("ACTIVE").astype(str).str.strip(),
            "SOURCE_SYSTEM": "ORACLE",
            "LOAD_DATE":     load_ts
        })
    else:
        df_oracle = pd.DataFrame(columns=cols)

    # POSTGRES
    if df_raw_postgres is not None and not df_raw_postgres.empty:
        df_raw_postgres.columns = df_raw_postgres.columns.str.upper()
        df_postgres = pd.DataFrame({
            "VENDOR_ID":   df_raw_postgres.get("VENDORID"),
            "VENDOR_CODE": df_raw_postgres.get("VENDORCODE").astype(str).str.strip(),
            "VENDOR_NAME": df_raw_postgres.get("VENDORNAME").astype(str).str.strip(),
            "COUNTRY":     df_raw_postgres.get("COUNTRY").astype(str).str.strip(),
            "VATNUMBER":   df_raw_postgres.get("VATNUMBER").astype(str).str.strip(),
            "STATUS":      df_raw_postgres.get("STATUS").fillna("ACTIVE").astype(str).str.strip(),
            "SOURCE_SYSTEM": "POSTGRES",
            "LOAD_DATE":     load_ts
        })
    else:
        df_postgres = pd.DataFrame(columns=cols)

    df_final = pd.concat([df_mssql, df_oracle, df_postgres], ignore_index=True)
    return df_final

def transform_dimdate(df_raw_mssql, df_raw_oracle, df_raw_postgres):
    import pandas as pd
    from datetime import datetime, timezone

    load_ts = datetime.now(timezone.utc)

    cols = [
        "DATE_KEY", "FULL_DATE", "YEAR", "MONTH", "DAY",
        "SOURCE_SYSTEM", "LOAD_DATE"
    ]

    def normalize(df, source):
        if df is None or df.empty:
            return pd.DataFrame(columns=cols)

        df.columns = df.columns.str.upper()

        df_norm = pd.DataFrame({
            "DATE_KEY": df["DATEKEY"],
            "YEAR": df["YEAR"],
            "MONTH": df["MONTH"],
            "SOURCE_SYSTEM": source,
            "LOAD_DATE": load_ts
        })

        # 🔥 Ricostruzione FULL_DATE da DATE_KEY
        df_norm["FULL_DATE"] = pd.to_datetime(
            df_norm["DATE_KEY"].astype(str),
            format="%Y%m%d",
            errors="coerce"
        )

        # 🔥 Ricostruzione DAY da FULL_DATE
        df_norm["DAY"] = df_norm["FULL_DATE"].dt.day

        return df_norm

    df_mssql = normalize(df_raw_mssql, "SQLSERVER")
    df_oracle = normalize(df_raw_oracle, "ORACLE")
    df_postgres = normalize(df_raw_postgres, "POSTGRES")

    df_final = pd.concat([df_mssql, df_oracle, df_postgres], ignore_index=True)

    # 🔥 Conversione finale per Snowflake (stringa YYYY-MM-DD)
    df_final["FULL_DATE"] = df_final["FULL_DATE"].dt.strftime("%Y-%m-%d")

    return df_final

def transform_fxrates(df):
    import pandas as pd

    # 1. FULL_DATE unificata
    df["RATE_DATE"] = (
    df.get("FULL_DATE_MSSQL")
    .fillna(df.get("FULL_DATE_ORACLE"))
    .fillna(df.get("FULL_DATE_PG"))
    )

    df["RATE_DATE"] = pd.to_datetime(df["RATE_DATE"], errors="coerce").dt.strftime("%Y-%m-%d")

    # 2. FROM_CURRENCY unificato
    df["FROM_CURRENCY"] = (
        df.get("FROM_CURRENCY_MSSQL")
        .fillna(df.get("FROM_CURRENCY_ORACLE"))
        .fillna(df.get("FROM_CURRENCY_PG"))
    )

    # 3. TO_CURRENCY unificato
    df["TO_CURRENCY"] = (
        df.get("TO_CURRENCY_MSSQL")
        .fillna(df.get("TO_CURRENCY_ORACLE"))
        .fillna(df.get("TO_CURRENCY_PG"))
    )

    # 4. EXCHANGE_RATE unificato
    df["EXCHANGE_RATE"] = (
        df.get("EXCHANGE_RATE_MSSQL")
        .fillna(df.get("EXCHANGE_RATE_ORACLE"))
        .fillna(df.get("EXCHANGE_RATE_PG"))
    ).astype(float)

    # 5. SOURCE_SYSTEM
    df["SOURCE_SYSTEM"] = "MULTI"

    # 6. LOAD_DATE
    df["LOAD_DATE"] = pd.Timestamp.utcnow()

    # 7. Selezione finale
    df = df[[
        "RATE_DATE",
        "FROM_CURRENCY",
        "TO_CURRENCY",
        "EXCHANGE_RATE",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    return df

def transform_facttransaction(df_sql, df_oracle, df_pg):
    import pandas as pd

    # ---------------------------------------------------------
    # FUNZIONE PER NORMALIZZARE COSTCENTERKEY (STRINGA)
    # ---------------------------------------------------------
    def normalize_costcenter(value):
        if pd.isna(value) or value == "":
            return "N/A"          # NULL → "N/A"
        return str(value)         # qualsiasi valore → stringa

    # ---------------------------------------------------------
    # 1️⃣ SQL SERVER
    # ---------------------------------------------------------
    df_sql = df_sql.rename(columns={
        "TransactionKey": "TRANSACTION_KEY",
        "DateKey": "DATE_KEY",
        "AccountKey": "ACCOUNT_KEY",
        "CostCenterKey": "COSTCENTER_KEY",
        "Amount": "AMOUNT",
        "Currency": "CURRENCY"
    })

    df_sql["COSTCENTER_KEY"] = df_sql["COSTCENTER_KEY"].apply(normalize_costcenter)
    df_sql["ACCOUNT_KEY"] = df_sql["ACCOUNT_KEY"].fillna(0).astype(int)

    df_sql["SOURCE_SYSTEM"] = "MSSQL"
    df_sql["LOAD_DATE"] = pd.Timestamp.utcnow()

    df_sql = df_sql[[
        "TRANSACTION_KEY",
        "DATE_KEY",
        "ACCOUNT_KEY",
        "COSTCENTER_KEY",
        "AMOUNT",
        "CURRENCY",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    # ---------------------------------------------------------
    # 2️⃣ ORACLE
    # ---------------------------------------------------------
    df_oracle = df_oracle.rename(columns={
        "TRANID": "TRANSACTION_KEY",
        "TRANDATE": "TransactionDate",
        "ACCOUNTCODE": "AccountCode",
        "COSTCENTERCODE": "CostCenterCode",
        "AMOUNT": "AMOUNT",
        "CURRENCYCODE": "CURRENCY"
    })

    df_oracle["DATE_KEY"] = pd.to_datetime(df_oracle["TransactionDate"]).dt.strftime("%Y%m%d").astype(int)
    df_oracle["ACCOUNT_KEY"] = 0
    df_oracle["COSTCENTER_KEY"] = df_oracle["CostCenterCode"].apply(normalize_costcenter)

    df_oracle["SOURCE_SYSTEM"] = "ORACLE"
    df_oracle["LOAD_DATE"] = pd.Timestamp.utcnow()

    df_oracle = df_oracle[[
        "TRANSACTION_KEY",
        "DATE_KEY",
        "ACCOUNT_KEY",
        "COSTCENTER_KEY",
        "AMOUNT",
        "CURRENCY",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    # ---------------------------------------------------------
    # 3️⃣ POSTGRES
    # ---------------------------------------------------------
    df_pg = df_pg.rename(columns={
        "tranid": "TRANSACTION_KEY",
        "trandate": "TransactionDate",
        "accountcode": "AccountCode",
        "costcentercode": "CostCenterCode",
        "amount": "AMOUNT",
        "currencycode": "CURRENCY"
    })

    df_pg["DATE_KEY"] = pd.to_datetime(df_pg["TransactionDate"]).dt.strftime("%Y%m%d").astype(int)
    df_pg["ACCOUNT_KEY"] = 0
    df_pg["COSTCENTER_KEY"] = df_pg["CostCenterCode"].apply(normalize_costcenter)

    df_pg["SOURCE_SYSTEM"] = "POSTGRES"
    df_pg["LOAD_DATE"] = pd.Timestamp.utcnow()

    df_pg = df_pg[[
        "TRANSACTION_KEY",
        "DATE_KEY",
        "ACCOUNT_KEY",
        "COSTCENTER_KEY",
        "AMOUNT",
        "CURRENCY",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    # ---------------------------------------------------------
    # 4️⃣ CONCAT FINALE
    # ---------------------------------------------------------
    df_final = pd.concat([df_sql, df_oracle, df_pg], ignore_index=True)

    return df_final

def account_pipeline(conn):
    log.info(">>> STAGING: DimAccount")

    table = "DimAccount"

    # 1) EXTRACT
    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    # 2) TRANSFORM (UNICA, COERENTE)
    df_transformed = transform_dimaccount(df_raw_mssql, df_raw_oracle, df_raw_postgres)

    print("\n=== DF TRANSFORMED HEAD ===")
    print(df_transformed.head(20))

    # 3) LOAD
    load_stg_dimaccount(conn, df_transformed)

    print(">>> STAGING DimAccount completata")
    print(f"Pipeline {table} completata con successo!")

def costcenter_pipeline(conn):
    print(">>> STAGING: DimCostCenter")

    table = "DimCostCenter"

    # 1. Estrazione dalle fonti
    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    # 2. Trasformazione
    df_transformed = transform_dimcostcenter(df_raw_mssql, df_raw_oracle, df_raw_postgres)

    # 3. Caricamento in staging
    load_stg_dimcostcenter(conn, df_transformed)

    print(">>> STAGING DimCostCenter completata")
    print(f"Pipeline {table} completata con successo!")

def date_pipeline(conn):
    print(">>> STAGING: DimDate")

    table = "DimDate"

    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    df_transformed = transform_dimdate(df_raw_mssql, df_raw_oracle, df_raw_postgres)

    # 🔥 FIX STABILE PER SNOWFLAKE
    df_transformed["FULL_DATE"] = pd.to_datetime(df_transformed["FULL_DATE"], errors="coerce").dt.strftime("%Y-%m-%d")

    load_stg_dimdate(conn, df_transformed)

    print(">>> STAGING DimDate completata")
    print(f"Pipeline {table} completata con successo!")

def currency_pipeline(conn):
    log.info(">>> STAGING: DimCurrency")

    table = "DimCurrency"

    # 1) EXTRACT
    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    # 2) TRANSFORM
    df_transformed = transform_dimcurrency(df_raw_mssql, df_raw_oracle, df_raw_postgres)

    df_transformed["FULL_DATE"] = pd.to_datetime(df_transformed["FULL_DATE"])

    # ❗ Rimuoviamo CURRENCY_ID perché NON esiste nella staging
    df_transformed = df_transformed[["CURRENCY_CODE", "CURRENCY_NAME", "SOURCE_SYSTEM", "LOAD_DATE"]]

    # 3) LOAD INTO STAGING
    load_stg_dimcurrency(conn, df_transformed)

    log.info(">>> STAGING DimCurrency completata")
    print("Pipeline DimCurrency completata con successo!")

def rate_pipeline(conn):
    print(">>> STAGING: FxRates")

    table = "FxRates"

    # 1. Estrazioni
    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    # 🔥 Rinomina preventiva per evitare duplicati
    df_raw_mssql = df_raw_mssql.rename(columns={
        "FxDateKey": "DATE_KEY_MSSQL",
        "FxDate": "FULL_DATE_MSSQL",
        "FromCurrency": "FROM_CURRENCY_MSSQL",
        "ToCurrency": "TO_CURRENCY_MSSQL",
        "FxRate": "EXCHANGE_RATE_MSSQL"
    })

    df_raw_oracle = df_raw_oracle.rename(columns={
        "RATE_DATE": "FULL_DATE_ORACLE",
        "FROM_CURRENCY": "FROM_CURRENCY_ORACLE",
        "TO_CURRENCY": "TO_CURRENCY_ORACLE",
        "EXCHANGE_RATE": "EXCHANGE_RATE_ORACLE"
    })

    df_raw_postgres = df_raw_postgres.rename(columns={
        "rate_date": "FULL_DATE_PG",
        "from_currency": "FROM_CURRENCY_PG",
        "to_currency": "TO_CURRENCY_PG",
        "exchange_rate": "EXCHANGE_RATE_PG"
    })

    # 2. Unione
    import pandas as pd
    df_raw = pd.concat([df_raw_mssql, df_raw_oracle, df_raw_postgres], ignore_index=True)

    # 3. Trasformazione
    df_transformed = transform_fxrates(df_raw)

    # 4. Caricamento
    load_stg_fxrates(conn, df_transformed)

    print(">>> STAGING FxRates completata")
    print(f"Pipeline {table} completata con successo!")

def vendor_pipeline(conn):
    log.info(">>> STAGING: DimVendor")

    table = "DimVendor"

    df_raw_mssql = extract_table_sqlserver(table)
    df_raw_oracle = extract_table_oracle(table)
    df_raw_postgres = extract_table_postgres(table)

    log.info(f"SQL Server rows: {len(df_raw_mssql)}")
    log.info(f"Oracle rows: {len(df_raw_oracle)}")
    log.info(f"Postgres rows: {len(df_raw_postgres)}")

    df_transformed = transform_dimvendor(df_raw_mssql, df_raw_oracle, df_raw_postgres)

    print("\n=== DF VENDOR TRANSFORMED HEAD ===")
    print(df_transformed.head(20))

    load_stg_dimvendor(conn, df_transformed)

    log.info(">>> STAGING DimVendor completata")
    print("Pipeline DimVendor completata con successo!")

def fact_pipeline(conn):
    print(">>> STAGING: FactTransaction")
    
    table = "FactTransaction"

    # 1. Estrazione
    df_sql = extract_table_sqlserver("FactTransaction")
    df_oracle = extract_table_oracle("FACTTRANSACTION")
    df_pg = extract_table_postgres("facttransaction")

    # 2. Trasformazione
    df_transformed = transform_facttransaction(df_sql, df_oracle, df_pg)

    # 3. Caricamento in staging
    load_stg_facttransaction(conn, df_transformed)

    print(">>> STAGING FactTransaction completata.")

    print(f"Pipeline {table} completata con successo!")
    
def run_pipeline():
   
    print("\nQuale pipeline vuoi eseguire?")
    print("1 = DimAccount")
    print("2 = DimCostCenter")
    print("3 = DimDate")
    print("4 = DimCurrency")
    print("5 = FxRates")
    print("6 = DimVendor")
    print("7 = FactTransaction")
    print("8 = Tutte le pipeline")

    scelta = input("\nInserisci il numero della pipeline da eseguire: ")

    # 🔥 Creiamo UNA SOLA connessione Snowflake per tutta l'esecuzione
    conn = get_snowflake_connection()
    log.info("Connessione Snowflake creata con successo.")

    try:
        if scelta == "1":
            log.info("Esecuzione pipeline: DimAccount")
            account_pipeline(conn)

        elif scelta == "2":
            log.info("Esecuzione pipeline: DimCostCenter")
            costcenter_pipeline(conn)

        elif scelta == "3":
            log.info("Esecuzione pipeline: DimDate")
            date_pipeline(conn)

        elif scelta == "4":
            log.info("Esecuzione pipeline: DimCurrency")
            currency_pipeline(conn)

        elif scelta == "5":
            log.info("Esecuzione pipeline: FxRates")
            rate_pipeline(conn)

        elif scelta == "6":
            log.info("Esecuzione pipeline: DimVendor")
            vendor_pipeline(conn)

        elif scelta == "7":
            log.info("Esecuzione pipeline: FactTransaction")
            fact_pipeline(conn)

        elif scelta == "8":
            log.info("Esecuzione di TUTTE le pipeline")
            account_pipeline(conn)
            costcenter_pipeline(conn)
            date_pipeline(conn)
            currency_pipeline(conn)
            rate_pipeline(conn)
            vendor_pipeline(conn)
            fact_pipeline(conn)

        else:
            log.error("Scelta non valida.")
            print("Scelta non valida. Riprova.")

    except Exception as e:
        log.exception(f"Errore durante l'esecuzione della pipeline: {e}")

    finally:
        # 🔥 Chiudiamo la connessione SEMPRE
        conn.close()
        log.info("Connessione Snowflake chiusa.")
    
if __name__ == "__main__":
    warnings.filterwarnings("ignore")

    # Logging avanzato: console + file
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),                     # Console
            logging.FileHandler("etl_pipeline.log")      # File di log
        ]
    )

    log = logging.getLogger()
    run_pipeline()