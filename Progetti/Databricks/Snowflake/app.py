import streamlit as st
import altair as alt
import pandas as pd
from snowflake.snowpark import Sessio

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

# ---------------------------------------------------------
# 2) QUERY SQL
# ---------------------------------------------------------
query = """
SELECT 
    CONCAT('SNOW-', UNIFORM(1000, 9999, RANDOM())) AS PRODUCT_ID,
    ABS(NORMAL(5, 3, RANDOM())) AS RATING,
    ABS(NORMAL(750, 200::FLOAT, RANDOM())) AS PRICE
FROM TABLE(GENERATOR(ROWCOUNT => 100))
"""

df_snowpark = session.sql(query)
df = df_snowpark.to_pandas()

# ---------------------------------------------------------
# 3) STREAMLIT UI
# ---------------------------------------------------------
st.title("Snowboard Product Ratings")

st.subheader("Dataset")
st.dataframe(df)

# Grafico Altair
chart = alt.Chart(df, title="Rating Distribution").mark_bar().encode(
    alt.X("RATING", bin=alt.Bin(step=2)),
    y='count()'
)

st.subheader("Distribuzione Rating")
st.altair_chart(chart, width="stretch")

# ---------------------------------------------------------
# 4) GRAFICO MATPLOTLIB
# ---------------------------------------------------------
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6,3))
price = df["PRICE"]

price.plot(kind="hist", density=True, bins=15, ax=ax)
price.plot(kind="kde", color='#c44e52', ax=ax)

median = price.median()
ax.axvline(median, 0, color='#dd8452', ls='--')
ax.text(median, 0.8, f'Median: {median:.2f}', ha='right', va='center', color='#dd8452', transform=ax.get_xaxis_transform())

plt.style.use("bmh")
plt.title("Price Distribution")
plt.xlabel("PRICE (binned)")

st.subheader("Distribuzione Prezzi")
st.pyplot(fig)