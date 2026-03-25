# main_pipeline.py

from merge_operations import (
    merge_dimaccount,
    merge_dimcostcenter,
    merge_dimcurrency,
    merge_dimvendor,
    merge_dimdate,
    merge_fxrates,
    merge_facttransaction
)
from config import SNOWFLAKE
import snowflake.connector

def run_main_pipeline():
    print(">>> Avvio MAIN pipeline (MERGE finali)")

    conn = snowflake.connector.connect(
        user=SNOWFLAKE["USER"],
        password=SNOWFLAKE["PASSWORD"],
        account=SNOWFLAKE["ACCOUNT"],
        warehouse=SNOWFLAKE["WAREHOUSE"],
        database=SNOWFLAKE["DATABASE"],
        schema=SNOWFLAKE["SCHEMA"]
    )

    # MERGE DELLE DIMENSIONI
    merge_dimaccount(conn)
    merge_dimcostcenter(conn)
    merge_dimcurrency(conn)
    merge_dimvendor(conn)
    merge_dimdate(conn)
    merge_fxrates(conn)
    merge_facttransaction(conn)

    conn.close()
    print(">>> MAIN pipeline completata")

if __name__ == "__main__":
    run_main_pipeline()
