# ============================
# CONFIGURAZIONE SQL SERVER
# ============================
SQLSERVER = {
    "SERVER":   "172.18.56.134,1433",
    "DATABASE": "FinanceDW",
    "USER":     "sa",
    "PASSWORD": "sql123!",
    "DRIVER":   "ODBC Driver 17 for SQL Server"
}

# ============================
# CONFIGURAZIONE ORACLE
# ============================
ORACLE = {
    "HOST":         "10.0.0.10",
    "PORT":         1521,
    "SERVICE_NAME": "XEPDB1",
    "USER":         "system",
    "PASSWORD":     "Oracle123!"
}

# ============================
# CONFIGURAZIONE POSTGRESQL
# ============================
POSTGRES = {
    "HOST":     "10.0.0.20",
    "PORT":     5432,
    "DATABASE": "accountingdw",
    "USER":     "postgres",
    "PASSWORD": "Postgres123!"
}

# ============================
# CONFIGURAZIONE SNOWFLAKE
# ============================
SNOWFLAKE = {
    "USER":      "cnichele",
    "PASSWORD":  "3CzKqJXBXA8IiP1sRiz6",
    "ACCOUNT":   "POGBDEZ-RJB91000",
    "WAREHOUSE": "ETL_WH",
    "DATABASE":  "ACCOUNTING_DW",
    "SCHEMA":    "DW"
}
