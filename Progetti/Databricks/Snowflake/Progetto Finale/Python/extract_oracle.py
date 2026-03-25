import oracledb
import pandas as pd
from config import ORACLE

def get_oracle_connection():
    """
    Connessione Oracle usando python-oracledb (compatibile con Python 3.11)
    """
    dsn = f"{ORACLE['HOST']}:{ORACLE['PORT']}/{ORACLE['SERVICE_NAME']}"

    conn = oracledb.connect(
        user=ORACLE["USER"],
        password=ORACLE["PASSWORD"],
        dsn=dsn
    )

    return conn


def extract_table_oracle(table_name):
    """
    Estrae una tabella Oracle e la restituisce come DataFrame Pandas
    """
    conn = get_oracle_connection()
    query = f"SELECT * FROM {table_name}"
    df = pd.read_sql(query, conn)
    conn.close()
    return df
