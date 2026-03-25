import snowflake.connector
from config import SNOWFLAKE

def get_snowflake_connection():
    return snowflake.connector.connect(
        user=SNOWFLAKE["USER"],
        password=SNOWFLAKE["PASSWORD"],
        account=SNOWFLAKE["ACCOUNT"],
        warehouse=SNOWFLAKE["WAREHOUSE"],
        database=SNOWFLAKE["DATABASE"],
        schema=SNOWFLAKE["SCHEMA"]
    )
