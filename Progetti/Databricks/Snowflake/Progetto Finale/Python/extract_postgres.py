import psycopg2
import pandas as pd
from config import POSTGRES

def get_postgres_connection():
    conn = psycopg2.connect(
        host=POSTGRES["HOST"],
        port=POSTGRES["PORT"],
        database=POSTGRES["DATABASE"],
        user=POSTGRES["USER"],
        password=POSTGRES["PASSWORD"]
    )
    return conn


def extract_table_postgres(table_name):
    conn = get_postgres_connection()
    query = f"SELECT * FROM {table_name};"
    df = pd.read_sql(query, conn)
    conn.close()
    return df