import streamlit as st
from snowflake.snowpark import Session

# --- Connessione a Snowflake ---
connection_parameters = {
    "account": "pogbdez-rjb91000",
    "user": "cnichele",
    "password": "3CzKqJXBXA8IiP1sRiz6",
    "role": "ACCOUNTADMIN",
    "warehouse": "COMPUTE_WH",
    "database": "SNOWFLAKE_LEARNING_DB",
    "schema": "PUBLIC"
}

session = Session.builder.configs(connection_parameters).create()

# Sliders
st.markdown("# Move the slider to adjust and watch the results update! 👇")

col1, col2 = st.columns(2)
with col1:
    mean = st.slider('Mean of RATING Distribution', 0, 10, 3)
with col2:
    stdev = st.slider('Standard Deviation of RATING Distribution', 0, 10, 5)

# Query dinamica
query = f"""
CREATE OR REPLACE TABLE SNOW_CATALOG AS
SELECT 
    CONCAT('SNOW-', UNIFORM(1000, 9999, RANDOM())) AS PRODUCT_ID,
    ABS(NORMAL({mean}, {stdev}, RANDOM())) AS RATING,
    ABS(NORMAL(750, 200::FLOAT, RANDOM())) AS PRICE
FROM TABLE(GENERATOR(ROWCOUNT => 100));
"""

session.sql(query).collect()

# Visualizza i dati
df = session.table("SNOW_CATALOG").to_pandas()
st.dataframe(df)
