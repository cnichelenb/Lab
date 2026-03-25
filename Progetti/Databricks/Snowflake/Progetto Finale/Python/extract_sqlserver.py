import pyodbc
import pandas as pd
from config import SQLSERVER

def get_connection():
    conn_str = (
        f"DRIVER={{{SQLSERVER['DRIVER']}}};"
        f"SERVER={SQLSERVER['SERVER']};"
        f"DATABASE={SQLSERVER['DATABASE']};"
        f"UID={SQLSERVER['USER']};"
        f"PWD={SQLSERVER['PASSWORD']};"
    )
    return pyodbc.connect(conn_str)

def extract_table_sqlserver(table_name):
    conn = get_connection()
    query = f"SELECT * FROM {table_name};"
    df = pd.read_sql(query, conn)
    conn.close()
    return df