from snowflake.connector.pandas_tools import write_pandas

import logging
log = logging.getLogger()

# ============================================================
#  STAGING LOADERS (TRUNCATE + INSERT)
# ============================================================

def load_stg_dimaccount(conn, df):
    schema = conn.schema
    log.info(">>> TRUNCATE ETL_STG_DIMACCOUNT")
    cursor = conn.cursor()
    cursor.execute(f"TRUNCATE TABLE {schema}.ETL_STG_DIMACCOUNT")

    log.info(f">>> write_pandas: {len(df)} righe")

    # Rinomina colonne
    df = df.rename(columns={
        "accountkey": "ACCOUNT_ID",
        "accountname": "ACCOUNT_NAME",
        "accountcode": "ACCOUNT_CODE",
        "source_system": "SOURCE_SYSTEM",
        "etl_load_timestamp": "LOAD_DATE"
    })

    # Mantieni solo le colonne richieste dalla STAGING
    df = df[[
        "ACCOUNT_ID",
        "ACCOUNT_NAME",
        "ACCOUNT_CODE",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    log.info(f"Colonne finali dopo selezione: {df.columns.tolist()}")

    write_pandas(conn, df, "ETL_STG_DIMACCOUNT")

    log.info(">>> Caricamento STAGING completato")
    cursor.close()


def load_stg_dimcostcenter(conn, df):
    cursor = conn.cursor()
    cursor.execute("TRUNCATE TABLE ETL_STG_DIMCOSTCENTER")
    write_pandas(conn, df, "ETL_STG_DIMCOSTCENTER")
    cursor.close()


def load_stg_dimcurrency(conn, df):
    cursor = conn.cursor()
    cursor.execute("TRUNCATE TABLE ETL_STG_DIMCURRENCY")
    write_pandas(conn, df, "ETL_STG_DIMCURRENCY")
    cursor.close()


def load_stg_dimdate(conn, df):
    cursor = conn.cursor()

    # 🔥 Ordine colonne ESATTO
    df = df[[
        "DATE_KEY",
        "FULL_DATE",
        "YEAR",
        "MONTH",
        "DAY",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    # 🔥 Conversioni sicure
    df["FULL_DATE"] = df["FULL_DATE"].astype(str)
    df["LOAD_DATE"] = df["LOAD_DATE"].astype(str)

    # 🔥 Conversione in tuple nell’ordine corretto
    rows = df.to_records(index=False).tolist()

    insert_sql = """
        INSERT INTO ETL_STG_DIMDATE (
            DATE_KEY, FULL_DATE, YEAR, MONTH, DAY, SOURCE_SYSTEM, LOAD_DATE
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute("TRUNCATE TABLE ETL_STG_DIMDATE")

    cursor.executemany(insert_sql, rows)
    cursor.close()

    print(">>> STAGING DIMDATE caricata")

def load_stg_dimvendor(conn, df):
    from snowflake.connector.pandas_tools import write_pandas

    # ci assicuriamo che le colonne siano esattamente quelle della staging
    df = df[[
        "VENDOR_ID",
        "VENDOR_CODE",
        "VENDOR_NAME",
        "COUNTRY",
        "VATNUMBER",
        "STATUS",
        "SOURCE_SYSTEM",
        "LOAD_DATE"
    ]]

    write_pandas(conn, df, "ETL_STG_DIMVENDOR")

def load_stg_fxrates(conn, df):
    from snowflake.connector.pandas_tools import write_pandas
    cursor = conn.cursor()

    cursor.execute("TRUNCATE TABLE ETL_STG_FXRATES")

    write_pandas(conn, df, "ETL_STG_FXRATES")
    cursor.close()
    print(">>> STAGING FXRATES caricata")

def load_stg_facttransaction(conn, df):
    from snowflake.connector.pandas_tools import write_pandas
    cursor = conn.cursor()

    print(">>> STAGING: FactTransaction")

    cursor.execute("TRUNCATE TABLE ETL_STG_FACTTRANSACTION")

    write_pandas(conn, df, "ETL_STG_FACTTRANSACTION")

    cursor.close()
    print(">>> STAGING FactTransaction caricata")

