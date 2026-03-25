import logging
import pandas as pd
from snowflake.snowpark import Session
from snowflake.snowpark.files import SnowflakeFile
from openpyxl import load_workbook

# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------
logger_name = 'excel_loader'
logger = logging.getLogger(logger_name)
logger.setLevel(logging.INFO)

# ---------------------------------------------------------
# SESSIONE SNOWFLAKE
# ---------------------------------------------------------
connection_parameters = {
    "account": "pogbdez-rjb91000",
    "user": "cnichele",
    "password": "3CzKqJXBXA8IiP1sRiz6",
    "role": "DEMO_ROLE",
    "warehouse": "DEMO_WH",
    "database": "DEMO_DB",
    "schema": "INTEGRATIONS"
}

session = Session.builder.configs(connection_parameters).create()

session.use_role("DEMO_ROLE")
session.use_database("DEMO_DB")
session.use_schema("INTEGRATIONS")

# ---------------------------------------------------------
# CREA STAGE INTERNO PERMANENTE
# ---------------------------------------------------------
session.sql("""
    CREATE STAGE IF NOT EXISTS DEMO_DB.INTEGRATIONS.EXCEL_INTERNAL_STAGE
""").collect()

# ---------------------------------------------------------
# LISTA FILE DA CARICARE
# ---------------------------------------------------------
df_files = pd.DataFrame([
    {
        "STAGE_FILE_PATH": "@DEMO_DB.INTEGRATIONS.EXCEL_STAGE/intro/order_detail.xlsx",
        "WORKSHEET_NAME": "order_detail",
        "TARGET_TABLE": "DEMO_DB.INTEGRATIONS.ORDER_DETAIL"
    },
    {
        "STAGE_FILE_PATH": "@DEMO_DB.INTEGRATIONS.EXCEL_STAGE/intro/location.xlsx",
        "WORKSHEET_NAME": "location",
        "TARGET_TABLE": "DEMO_DB.INTEGRATIONS.LOCATION"
    }
])

print("File da caricare:")
print(df_files)

# ---------------------------------------------------------
# FUNZIONE ROBUSTA
# ---------------------------------------------------------
def load_excel_worksheet_to_table(session, external_path, worksheet_name, target_table):
    filename = external_path.split('/')[-1]

    # Lista dei file presenti nello stage interno
    copied = session.sql("""
        LIST @DEMO_DB.INTEGRATIONS.EXCEL_INTERNAL_STAGE
    """).to_pandas()

    # Trova la colonna che contiene il nome del file
    file_column = [c for c in copied.columns if "name" in c.lower()][0]

    # Cerca il file corrispondente (Snowflake può rinominarlo)
    matching = [f for f in copied[file_column].values if filename in f]

    if not matching:
        raise FileNotFoundError(f"Il file {filename} NON è nello stage interno.")

    # 🔥 FIX: rimuove il prefisso "excel_internal_stage/"
    internal_file = matching[0].split('/')[-1]

    # Legge il file Excel dallo stage interno
    with SnowflakeFile.open(
        f"@DEMO_DB.INTEGRATIONS.EXCEL_INTERNAL_STAGE/{internal_file}", "rb"
    ) as f:
        workbook = load_workbook(f)
        # Usa sempre il primo foglio del file Excel
        sheet = workbook[workbook.sheetnames[0]]

    # Estrae i dati
    data = sheet.values
    columns = next(data)
    df = pd.DataFrame(data, columns=columns)

    # Svuota la tabella prima del caricamento
    session.sql(f"TRUNCATE TABLE {target_table}").collect()

    # Carica i dati
    session.create_dataframe(df).write.mode("append").save_as_table(target_table)

    print(f"Caricati {len(df)} record in {target_table}")

# ---------------------------------------------------------
# LOOP DI CARICAMENTO
# ---------------------------------------------------------
for _, row in df_files.iterrows():
    print(f"Caricamento file: {row['STAGE_FILE_PATH']}")
    load_excel_worksheet_to_table(
        session,
        row["STAGE_FILE_PATH"],
        row["WORKSHEET_NAME"],
        row["TARGET_TABLE"]
    )

print("Caricamento completato.")
