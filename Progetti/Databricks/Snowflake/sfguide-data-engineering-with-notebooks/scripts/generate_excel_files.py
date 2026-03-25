import os
import pandas as pd
from openpyxl import Workbook
import zipfile

# === 1. Crea la cartella intro/ ===
folder = "intro"
os.makedirs(folder, exist_ok=True)

# === 2. Definizione dei dataset ===

files_data = {
    "order_detail.xlsx": {
        "columns": ["ORDER_ID", "PRODUCT_ID", "QUANTITY", "PRICE"],
        "rows": [
            [1001, "P001", 2, 19.99],
            [1001, "P002", 1, 9.99],
            [1002, "P003", 3, 5.50],
        ],
    },
    "order_header.xlsx": {
        "columns": ["ORDER_ID", "CUSTOMER_ID", "ORDER_DATE", "LOCATION_ID"],
        "rows": [
            [1001, "C001", "2024-01-10", "L01"],
            [1002, "C002", "2024-01-11", "L02"],
        ],
    },
    "customer.xlsx": {
        "columns": ["CUSTOMER_ID", "FIRST_NAME", "LAST_NAME", "EMAIL"],
        "rows": [
            ["C001", "Mario", "Rossi", "mario.rossi@example.com"],
            ["C002", "Anna", "Bianchi", "anna.bianchi@example.com"],
        ],
    },
    "location.xlsx": {
        "columns": ["LOCATION_ID", "CITY", "COUNTRY"],
        "rows": [
            ["L01", "Milano", "Italy"],
            ["L02", "Roma", "Italy"],
        ],
    },
    "product.xlsx": {
        "columns": ["PRODUCT_ID", "PRODUCT_NAME", "CATEGORY"],
        "rows": [
            ["P001", "T-Shirt", "Apparel"],
            ["P002", "Mug", "Accessories"],
            ["P003", "Pen", "Stationery"],
        ],
    },
}

# === 3. Creazione dei file Excel ===

for filename, data in files_data.items():
    df = pd.DataFrame(data["rows"], columns=data["columns"])
    file_path = os.path.join(folder, filename)
    df.to_excel(file_path, index=False)
    print(f"Creato: {file_path}")

# === 4. Creazione dello ZIP ===

zip_filename = "excel_files.zip"
with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
    for filename in files_data.keys():
        file_path = os.path.join(folder, filename)
        zipf.write(file_path, arcname=f"intro/{filename}")

print(f"\nZIP creato: {zip_filename}")
