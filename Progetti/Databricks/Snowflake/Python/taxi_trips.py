from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

connection_parameters = {
    "account": "pogbdez-rjb91000",
    "user": "cnichele",
    "password": "3CzKqJXBXA8IiP1sRiz6",
    "role": "ACCOUNTADMIN",
    "warehouse": "DEMO_WH",
    "database": "DEMO_DB",
    "schema": "INTEGRATIONS"
}

session = Session.builder.configs(connection_parameters).create()

print("Sessione Snowpark creata!")

df = session.table("TAXI_TRIPS_CURATED")
# df.show()

avg_duration = df.select_expr("AVG(TRIP_DURATION_MIN)").collect()
print("Durata media del viaggio:", avg_duration)

df2 = df.with_column("FARE_PLUS_TIP", col("FARE_AMOUNT") + col("TIP_AMOUNT"))
df2.show()

df_filtered = df.filter(df["TRIP_DISTANCE"] > 5)
df_filtered.write.save_as_table("TAXI_TRIPS_LONG", mode="overwrite")
