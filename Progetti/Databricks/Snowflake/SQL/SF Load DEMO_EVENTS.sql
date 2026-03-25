USE ROLE DEMO_ROLE;
USE WAREHOUSE DEMO_WH;
USE DATABASE DEMO_DB;
USE SCHEMA INTEGRATIONS;

INSERT INTO DEMO_EVENTS (
    TIMESTAMP,
    VALUE,
    RESOURCE_ATTRIBUTES,
    RECORD_ATTRIBUTES,
    RECORD_TYPE
)
SELECT
    DATEADD(minute, -5, CURRENT_TIMESTAMP()),
    'Notebook executed successfully',
    '{"snow.service.name": "NOTEBOOK_SERVICE"}',
    '{"severity_text": "INFO"}',
    'LOG'
UNION ALL
SELECT
    DATEADD(minute, -12, CURRENT_TIMESTAMP()),
    'Loading daily city metrics',
    '{"snow.service.name": "NOTEBOOK_SERVICE"}',
    '{"severity_text": "INFO"}',
    'LOG'
UNION ALL
SELECT
    DATEADD(minute, -20, CURRENT_TIMESTAMP()),
    'Warehouse DEMO_WH resumed',
    '{"snow.service.name": "WAREHOUSE_SERVICE"}',
    '{"severity_text": "INFO"}',
    'LOG'
UNION ALL
SELECT
    DATEADD(minute, -30, CURRENT_TIMESTAMP()),
    'Error reading Excel file: missing sheet',
    '{"snow.service.name": "NOTEBOOK_SERVICE"}',
    '{"severity_text": "ERROR"}',
    'LOG'
UNION ALL
SELECT
    DATEADD(minute, -45, CURRENT_TIMESTAMP()),
    'Pipeline started',
    '{"snow.service.name": "PIPELINE_SERVICE"}',
    '{"severity_text": "INFO"}',
    'LOG'
UNION ALL
SELECT
    DATEADD(minute, -50, CURRENT_TIMESTAMP()),
    'Pipeline failed: invalid JSON format',
    '{"snow.service.name": "PIPELINE_SERVICE"}',
    '{"severity_text": "ERROR"}',
    'LOG';
