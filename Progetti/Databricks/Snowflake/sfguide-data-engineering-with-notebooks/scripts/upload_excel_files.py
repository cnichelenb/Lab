import os
import logging
from snowflake.snowpark import Session

# === CONFIGURAZIONE LOGGING ===
logger = logging.getLogger("excel_uploader")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# === PARAMETRI DI CONNESSIONE SNOWFLAKE ===
connection_parameters = {
    "account": "POGBDEZ-RJB91000",
    "user": "CNICHELE",
    "password": "3CzKqJXBXA8IiP1sRiz6",
    "role": "DEMO_ROLE",
    "warehouse": "DEMO_WH",
    "database": "DEMO_DB",
    "schema": "INTEGRATIONS"
}

session = Session.builder.configs(connection_parameters).create()
logger.info("Connessione a Snowflake stabilita.")

# === PERCORSO LOCALE DEI FILE ===
LOCAL_FOLDER = "intro"
STAGE_PATH = "@DEMO_DB.INTEGRATIONS.EXCEL_STAGE/intro/"

# === VERIFICA CARTELLA LOCALE ===
if not os.path.exists(LOCAL_FOLDER):
    raise FileNotFoundError(f"La cartella '{LOCAL_FOLDER}' non esiste. Genera prima i file Excel.")

files = [f for f in os.listdir(LOCAL_FOLDER) if f.endswith(".xlsx")]

if not files:
    raise FileNotFoundError("Nessun file .xlsx trovato nella cartella 'intro/'.")

logger.info(f"Trovati {len(files)} file Excel da caricare: {files}")

# === CARICAMENTO FILE NELLO STAGE ===
for filename in files:
    local_path = os.path.join(LOCAL_FOLDER, filename)
    logger.info(f"Caricamento di {filename} nello stage...")

    put_result = session.file.put(
        local_path,
        STAGE_PATH,
        auto_compress=False,
        overwrite=True
    )

    logger.info(f"Risultato PUT per {filename}: {put_result}")

logger.info("Tutti i file Excel sono stati caricati nello stage con successo.")

# === (OPZIONALE) LISTA DEI FILE NELLO STAGE ===
logger.info("Contenuto dello stage:")
session.sql(f"LIST {STAGE_PATH}").show()
