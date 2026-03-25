import sys
import logging
from snowflake.snowpark import Session

# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------
logger_name = 'demo_logger'
logger = logging.getLogger(logger_name)
logger.setLevel(logging.INFO)

# Default values
notebook_name = '02_load_daily_city_metrics.py'
database_name = 'DEMO_DB'
schema_name = 'DEV_SCHEMA'
role_name = 'DEMO_ROLE'

# Override with CLI arguments (optional)
if len(sys.argv) > 1:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--database-name', type=str)
    parser.add_argument('--schema-name', type=str)
    parser.add_argument('--role-name', type=str)
    args = parser.parse_args()

    database_name = args.database_name or database_name
    schema_name = args.schema_name or schema_name
    role_name = args.role_name or role_name

# ---------------------------------------------------------
# CREATE SNOWFLAKE SESSION (VS CODE VERSION)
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

# ---------------------------------------------------------
# SET CONTEXT
# ---------------------------------------------------------
session.use_role(role_name)
session.use_database(database_name)
session.use_schema(schema_name)

# ---------------------------------------------------------
# LOG SESSION CONTEXT
# ---------------------------------------------------------
context = session.sql("""
    SELECT OBJECT_CONSTRUCT(
        'current_user', CURRENT_USER(),
        'current_role', CURRENT_ROLE(),
        'current_secondary_roles', PARSE_JSON(CURRENT_SECONDARY_ROLES()),
        'current_database', CURRENT_DATABASE(),
        'current_schema', CURRENT_SCHEMA()
    ) AS session_context
""").collect()[0]["SESSION_CONTEXT"]

logger.info(f"Begin executing script {notebook_name}")
logger.info(f"Using parameters database: {database_name}, schema: {schema_name}, role: {role_name}")
logger.info(f"Using session context: {context}")
