-- Unity Catalog layout: one catalog, governed schemas per layer.
CREATE CATALOG IF NOT EXISTS insurance_lakehouse;
CREATE SCHEMA IF NOT EXISTS insurance_lakehouse.bronze;
CREATE SCHEMA IF NOT EXISTS insurance_lakehouse.silver;
CREATE SCHEMA IF NOT EXISTS insurance_lakehouse.gold;
CREATE SCHEMA IF NOT EXISTS insurance_lakehouse.quarantine;

-- Gold is what BI / AI reads. Bronze stays restricted.
GRANT SELECT ON SCHEMA insurance_lakehouse.gold TO `data_consumers`;
GRANT SELECT ON SCHEMA insurance_lakehouse.silver TO `data_engineers`;
