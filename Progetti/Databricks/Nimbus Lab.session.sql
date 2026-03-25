--SHOW CATALOGS;
--SHOW SCHEMAS IN samples;
SHOW VOLUMES IN samples;

SHOW CATALOGS;
SHOW SCHEMAS IN databricks_simulated_e_commerce_clickstream_data;
SHOW VOLUMES IN databricks_simulated_e_commerce_clickstream_data.v01;
LIST '/Volumes/databricks_simulated_e_commerce_clickstream_data/v01/raw';
LIST '/Volumes/customer_cat/default/get_started_upload_demo';
SELECT *
FROM csv.`/Volumes/customer_cat/default/get_started_upload_demo/customers.csv`;

LIST '/Volumes/customer_cat/default/get_started_upload_demo';

-- Attentare quanto all'uso del catalog corretto
USE CATALOG customer_cat;

SELECT *
FROM csv.`/Volumes/customer_cat/default/get_started_upload_demo/customers.csv`;

CREATE OR REPLACE TABLE customer_cat.default.demo_customers_vscode AS
SELECT *
FROM csv.`/Volumes/customer_cat/default/get_started_upload_demo/customers.csv`;

SELECT * FROM default.demo_customers_py;

SHOW TABLES IN customer_cat.default;

DROP TABLE default.demo_customer_py;

CREATE OR REPLACE TABLE customer_cat.default.demo_sales 
(order_id STRING, 
email STRING, 
transactions_timestamp STRING, 
total_item_quantity INT, 
purchase_revenue_in_usd DOUBLE, 
unique_items INT, 
items STRING );


COPY INTO customer_cat.default.demo_sales 
FROM '/Volumes/databricks_simulated_e_commerce_clickstream_data/v01/raw/sales-csv/'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true');

INSERT INTO customer_cat.default.demo_sales
SELECT
  split(value, '\\|')[0] AS order_id,
  split(value, '\\|')[1] AS email,
  split(value, '\\|')[2] AS transactions_timestamp,
  split(value, '\\|')[3] AS total_item_quantity,
  split(value, '\\|')[4] AS purchase_revenue_in_usd,
  split(value, '\\|')[5] AS unique_items,
  split(value, '\\|')[6] AS items
FROM text.`/Volumes/databricks_simulated_e_commerce_clickstream_data/v01/raw/sales-csv/`
WHERE value NOT LIKE 'order_id%';

SELECT COUNT(*) FROM customer_cat.default.demo_sales;

CREATE OR REPLACE TABLE customer_cat.default.demo_trips_clean AS
SELECT
  -- Durata corsa in minuti
  timestampdiff(MINUTE, tpep_pickup_datetime, tpep_dropoff_datetime) AS ride_minutes,

  -- Pickup: data, anno, mese, giorno della settimana
  date(tpep_pickup_datetime) AS pickup_date,
  year(tpep_pickup_datetime) AS pickup_year,
  month(tpep_pickup_datetime) AS pickup_month,
  dayofweek(tpep_pickup_datetime) AS pickup_day_num,
  date_format(tpep_pickup_datetime, 'EEEE') AS pickup_day_name,

  -- Dropoff: data, anno, mese, giorno della settimana
  date(tpep_dropoff_datetime) AS dropoff_date,
  year(tpep_dropoff_datetime) AS dropoff_year,
  month(tpep_dropoff_datetime) AS dropoff_month,
  dayofweek(tpep_dropoff_datetime) AS dropoff_day_num,
  date_format(tpep_dropoff_datetime, 'EEEE') AS dropoff_day_name,

  -- Colonne originali
  trip_distance,
  fare_amount,

  -- Costi
  round(try_divide(fare_amount, ride_minutes), 2) AS cost_per_minute,
  round(try_divide(fare_amount, trip_distance), 2) AS cost_per_mile,

  -- Velocità media in MPH
  round(try_divide(trip_distance, ride_minutes / 60.0), 2) AS avg_speed_mph,

  -- ZIP originali
  pickup_zip,
  dropoff_zip,

  -- Pickup → Dropoff
  concat(pickup_zip, '-', dropoff_zip) AS pickup_dropoff
FROM samples.nyctaxi.trips;



SELECT * FROM customer_cat.default.demo_trips_clean;

SELECT
    pickup_day_name,
    round(avg(cost_per_mile), 2) AS avg_cost_per_mile
FROM customer_cat.default.demo_trips_clean
GROUP BY pickup_day_name
ORDER BY avg_cost_per_mile DESC;

SELECT
    pickup_date,
    COUNT(*) AS total_rides
FROM customer_cat.default.demo_trips_clean
GROUP BY pickup_date
ORDER BY pickup_date;
