#------------------------------------------------------------------------------
# Hands-On Lab: Intro to Data Engineering with Notebooks
# Script:       deploy_task_dag.py
# Author:       Jeremiah Hansen (modificato per VS Code da Carlos + Copilot)
# Last Updated: 09/03/2026
#------------------------------------------------------------------------------

from snowflake.snowpark import Session
from snowflake.core import Root
from snowflake.core.task.dagv1 import DAGOperation, DAG, DAGTask
from datetime import timedelta
import sys
from snowflake.snowpark import Session

# ------------------------------------------------------------------------------
# CREA UNA SESSIONE SNOWPARK (VERSIONE STABILE PER VS CODE)
# ------------------------------------------------------------------------------
def get_snowpark_session():
    print("Creating Snowpark session (VS Code mode)")

    connection_parameters = {
        "account": "pogbdez-rjb91000",
        "user": "cnichele",
        "password": "3CzKqJXBXA8IiP1sRiz6",   # <-- metti la tua password
        "role": "DEMO_ROLE",
        "warehouse": "DEMO_WH",
        "database": "DEMO_DB",
        "schema": "INTEGRATIONS"
    }

    return Session.builder.configs(connection_parameters).create()



# ------------------------------------------------------------------------------
# FUNZIONE PRINCIPALE
# ------------------------------------------------------------------------------
def main(session: Session, database_name: str, schema_name: str, notebook_project_name: str) -> str:

    warehouse_name = "DEMO_WH"
    dag_name = "DEMO_DAG"
    compute_pool = "SYSTEM_COMPUTE_POOL_CPU"
    runtime = "V2.2-CPU-PY3.12"
    external_access_integration = "PYPI_ACCESS_INTEGRATION"

    api_root = Root(session)
    schema = api_root.databases[database_name].schemas[schema_name]
    dag_op = DAGOperation(schema)

    print(f"Defining DAG: {dag_name}")
    print(f"  Notebook project: {database_name}.{schema_name}.{notebook_project_name}")
    print(f"  Compute pool: {compute_pool}")
    print(f"  Runtime: {runtime}")

    # Define the DAG
    with DAG(dag_name, schedule=timedelta(days=1), warehouse=warehouse_name) as dag:
        dag_task1 = DAGTask(
            "LOAD_EXCEL_FILES_TASK",
            definition=f"""
                EXECUTE NOTEBOOK PROJECT {database_name}.{schema_name}.{notebook_project_name}
                    MAIN_FILE = '01_load_excel_files.ipynb'
                    COMPUTE_POOL = {compute_pool}
                    RUNTIME = '{runtime}'
                    QUERY_WAREHOUSE = {warehouse_name}
                    EXTERNAL_ACCESS_INTEGRATIONS = ('{external_access_integration}')
                    ARGUMENTS = '--database-name {database_name} --schema-name {schema_name}'
            """,
            warehouse=warehouse_name
        )

        dag_task2 = DAGTask(
            "LOAD_DAILY_CITY_METRICS",
            definition=f"""
                EXECUTE NOTEBOOK PROJECT {database_name}.{schema_name}.{notebook_project_name}
                    MAIN_FILE = '02_load_daily_city_metrics.ipynb'
                    COMPUTE_POOL = {compute_pool}
                    RUNTIME = '{runtime}'
                    QUERY_WAREHOUSE = {warehouse_name}
                    ARGUMENTS = '--database-name {database_name} --schema-name {schema_name}'
            """,
            warehouse=warehouse_name
        )

        # Define dependencies
        dag_task1 >> dag_task2

    print("  Task 1: LOAD_EXCEL_FILES_TASK -> 01_load_excel_files.ipynb")
    print("  Task 2: LOAD_DAILY_CITY_METRICS -> 02_load_daily_city_metrics.ipynb")

    # Deploy the DAG
    print(f"Deploying DAG to {database_name}.{schema_name}...")
    dag_op.deploy(dag, mode="orreplace")

    return f"DAG {dag_name} deployed successfully"


# ------------------------------------------------------------------------------
# ESECUZIONE DA TERMINALE (VS CODE)
# ------------------------------------------------------------------------------
if __name__ == "__main__":

    if len(sys.argv) != 4:
        print("Usage: python deploy_task_dag.py <database> <schema> <notebook_project>")
        sys.exit(1)

    database = sys.argv[1]
    schema = sys.argv[2]
    project = sys.argv[3]

    session = get_snowpark_session()

    print(main(session, database, schema, project))
