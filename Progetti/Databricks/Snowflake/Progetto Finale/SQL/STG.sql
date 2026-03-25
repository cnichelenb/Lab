USE WAREHOUSE ETL_WH;
USE DATABASE ACCOUNTING_DW;
USE SCHEMA DW;
------------------------------------------------------------
-- STAGING: DIMACCOUNT
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ETL_STG_DIMACCOUNT (
    ACCOUNT_ID        VARCHAR,     -- SQL Server / Oracle (NULL per Postgres)
    ACCOUNT_CODE      VARCHAR,     -- CHIAVE NATURALE
    ACCOUNT_NAME      VARCHAR,
    ACCOUNT_TYPE      VARCHAR,
    SOURCE_SYSTEM     VARCHAR,
    LOAD_DATE         TIMESTAMP
);

------------------------------------------------------------
-- STAGING: DIMCOSTCENTER
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ETL_STG_DIMCOSTCENTER (
    COSTCENTER_ID       VARCHAR,     -- SQL Server / Oracle (NULL per Postgres)
    COSTCENTER_CODE     VARCHAR,     -- CHIAVE NATURALE (tutte le fonti)
    COSTCENTER_NAME     VARCHAR,
    SOURCE_SYSTEM       VARCHAR,
    LOAD_DATE           TIMESTAMP
);
------------------------------------------------------------
-- STAGING: DIMDATE
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ACCOUNTING_DW.DW.ETL_STG_DIMDATE (
    DATE_KEY            INTEGER,
    FULL_DATE           DATE,
    YEAR                INTEGER,
    MONTH               INTEGER,
    DAY                 INTEGER,
    SOURCE_SYSTEM       VARCHAR,
    LOAD_DATE           TIMESTAMP_NTZ
);

------------------------------------------------------------
-- STAGING: DIMCURRENCY
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ETL_STG_DIMCURRENCY (
    CURRENCY_CODE     VARCHAR,
    CURRENCY_NAME     VARCHAR,
    SOURCE_SYSTEM     VARCHAR,
    LOAD_DATE         TIMESTAMP
);

------------------------------------------------------------
-- STAGING: FXRATES
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ETL_STG_FXRATES (
    RATE_DATE         DATE,
    FROM_CURRENCY     VARCHAR,
    TO_CURRENCY       VARCHAR,
    EXCHANGE_RATE     FLOAT,
    SOURCE_SYSTEM     VARCHAR,
    LOAD_DATE         TIMESTAMP
);

------------------------------------------------------------
-- STAGING: DIMVENDOR
------------------------------------------------------------
CREATE OR REPLACE TRANSIENT TABLE ETL_STG_DIMVENDOR (
    VENDOR_ID       VARCHAR,
    VENDOR_CODE     VARCHAR,
    VENDOR_NAME     VARCHAR,
    COUNTRY         VARCHAR,
    VATNUMBER       VARCHAR,
    STATUS          VARCHAR,
    SOURCE_SYSTEM   VARCHAR,
    LOAD_DATE       TIMESTAMP_NTZ
);


------------------------------------------------------------
-- STAGING: FACTTRANSACTION
------------------------------------------------------------
CREATE OR REPLACE TABLE ETL_STG_FACTTRANSACTION (
    TRANSACTION_KEY NUMBER,
    DATE_KEY NUMBER,
    ACCOUNT_KEY NUMBER,
    COSTCENTER_KEY NUMBER,
    AMOUNT NUMBER(18,2),
    CURRENCY VARCHAR,
    SOURCE_SYSTEM VARCHAR,
    LOAD_DATE TIMESTAMP_NTZ
);

