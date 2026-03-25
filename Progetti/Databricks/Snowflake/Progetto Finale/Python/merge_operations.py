# merge_operations.py
# Modulo dedicato alle operazioni di MERGE su Snowflake

from config import SNOWFLAKE

SCHEMA = SNOWFLAKE["SCHEMA"]   # es: ACCOUNTING_DW.DW

# ---------------------------------------------------------
# DIMACCOUNT
# ---------------------------------------------------------
def merge_dimaccount(conn):
    print(">>> MERGE INTO DIMACCOUNT")

    merge_sql = f"""
        MERGE INTO {SCHEMA}.DIMACCOUNT AS T
        USING {SCHEMA}.ETL_STG_DIMACCOUNT AS S
        ON T.ACCOUNTCODE = S.ACCOUNT_CODE
        
        WHEN NOT MATCHED THEN
            INSERT (
                ACCOUNTID,
                ACCOUNTCODE,
                ACCOUNTNAME,
                SOURCE_SYSTEM,
                ETL_LOAD_TIMESTAMP
            )
            VALUES (
                S.ACCOUNT_ID,
                S.ACCOUNT_CODE,
                S.ACCOUNT_NAME,
                S.SOURCE_SYSTEM,
                S.LOAD_DATE
            );
    """

    cs = conn.cursor()
    cs.execute(merge_sql)
    cs.close()
    print(">>> MERGE DIMACCOUNT completato.")


# ---------------------------------------------------------
# DIMCOSTCENTER
# ---------------------------------------------------------
def merge_dimcostcenter(conn):
    print(">>> MERGE INTO DIMCOSTCENTER")

    merge_sql = f"""
        MERGE INTO {SCHEMA}.DIMCOSTCENTER AS T
        USING {SCHEMA}.ETL_STG_DIMCOSTCENTER AS S
        ON T.COSTCENTERCODE = S.COSTCENTER_CODE
        
        WHEN NOT MATCHED THEN
            INSERT (
                COSTCENTERCODE,
                COSTCENTERNAME,
                SOURCE_SYSTEM,
                ETL_LOAD_TIMESTAMP
            )
            VALUES (
                S.COSTCENTER_CODE,
                S.COSTCENTER_NAME,
                S.SOURCE_SYSTEM,
                S.LOAD_DATE
            );
    """

    cs = conn.cursor()
    cs.execute(merge_sql)
    cs.close()
    print(">>> MERGE DIMCOSTCENTER completato.")


# ---------------------------------------------------------
# DIMCURRENCY
# ---------------------------------------------------------
def merge_dimcurrency(conn):
    print(">>> MERGE INTO DIMCURRENCY")

    merge_sql = f"""
        MERGE INTO {SCHEMA}.DIMCURRENCY AS T
        USING {SCHEMA}.ETL_STG_DIMCURRENCY AS S
        ON T.CURRENCYCODE = S.CURRENCY_CODE

        WHEN NOT MATCHED THEN
            INSERT (
                CURRENCYCODE,
                CURRENCYNAME,
                SOURCE_SYSTEM,
                ETL_LOAD_TIMESTAMP
            )
            VALUES (
                S.CURRENCY_CODE,
                S.CURRENCY_NAME,
                S.SOURCE_SYSTEM,
                S.LOAD_DATE
            );
    """

    cs = conn.cursor()
    cs.execute(merge_sql)
    cs.close()
    print(">>> MERGE DIMCURRENCY completato.")


# ---------------------------------------------------------
# DIMVENDOR
# ---------------------------------------------------------
def merge_dimvendor(conn):
    print(">>> MERGE INTO DIMVENDOR")

    merge_sql = f"""
        MERGE INTO {SCHEMA}.DIMVENDOR AS T
        USING {SCHEMA}.ETL_STG_DIMVENDOR AS S
        ON T.VENDORCODE = S.VENDOR_CODE

        WHEN NOT MATCHED THEN
            INSERT (
                VENDORCODE,
                VENDORNAME,
                COUNTRY,
                VATNUMBER,
                STATUS,
                SOURCE_SYSTEM,
                ETL_LOAD_TIMESTAMP
            )
            VALUES (
                S.VENDOR_CODE,
                S.VENDOR_NAME,
                S.COUNTRY,
                S.VATNUMBER,
                S.STATUS,
                S.SOURCE_SYSTEM,
                S.LOAD_DATE
            );
    """

    cs = conn.cursor()
    cs.execute(merge_sql)
    cs.close()
    print(">>> MERGE DIMVENDOR completato.")

def merge_dimdate(conn):
    print(">>> MERGE INTO DIMDATE")

    merge_sql = f"""
        MERGE INTO ACCOUNTING_DW.DW.DIMDATE AS T
        USING ACCOUNTING_DW.DW.ETL_STG_DIMDATE AS S
        ON T.DATEKEY = S.DATE_KEY

        WHEN NOT MATCHED THEN
            INSERT (
                DATEKEY, FULLDATE, YEAR, MONTH, DAY,
                SOURCE_SYSTEM, ETL_LOAD_TIMESTAMP
            )
            VALUES (
                S.DATE_KEY, S.FULL_DATE, S.YEAR, S.MONTH, S.DAY,
                S.SOURCE_SYSTEM, S.LOAD_DATE
            );
    """

    cs = conn.cursor()
    cs.execute(merge_sql)
    cs.close()
    print(">>> MERGE DIMDATE completato.")

def merge_fxrates(conn):
    print(">>> MERGE INTO FXRATES")
    cursor = conn.cursor()
    merge_sql = """
    MERGE INTO FXRATES AS T
    USING ETL_STG_FXRATES AS S
    ON  T.RATE_DATE      = S.RATE_DATE
    AND T.FROM_CURRENCY  = S.FROM_CURRENCY
    AND T.TO_CURRENCY    = S.TO_CURRENCY

    WHEN NOT MATCHED THEN INSERT (
        RATE_DATE,
        FROM_CURRENCY,
        TO_CURRENCY,
        EXCHANGE_RATE,
        SOURCE_SYSTEM,
        ETL_LOAD_TIMESTAMP
    ) VALUES (
        S.RATE_DATE,
        S.FROM_CURRENCY,
        S.TO_CURRENCY,
        S.EXCHANGE_RATE,
        S.SOURCE_SYSTEM,
        S.LOAD_DATE
    );
    """
    cursor.execute(merge_sql)
    cursor.close()
    print(">>> MERGE FXRATES completato")

def merge_facttransaction(conn):
    cursor = conn.cursor()
    print(">>> MERGE: FactTransaction")

    merge_sql = """
    MERGE INTO FACTTRANSACTION AS T
    USING ETL_STG_FACTTRANSACTION AS S
    ON T.TRANSACTION_KEY = S.TRANSACTION_KEY

    WHEN NOT MATCHED THEN INSERT (
        TRANSACTION_KEY,
        DATE_KEY,
        ACCOUNT_KEY,
        COSTCENTER_KEY,
        AMOUNT,
        CURRENCY,
        SOURCE_SYSTEM,
        ETL_LOAD_TIMESTAMP
    ) VALUES (
        S.TRANSACTION_KEY,
        S.DATE_KEY,
        S.ACCOUNT_KEY,
        S.COSTCENTER_KEY,
        S.AMOUNT,
        S.CURRENCY,
        S.SOURCE_SYSTEM,
        S.LOAD_DATE
    );
    """

    cursor.execute(merge_sql)
    cursor.close()
    print(">>> MERGE FactTransaction completato.")
