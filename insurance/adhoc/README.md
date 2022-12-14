# Ad-hoc Insurance Requests
### 2022-12-13

This folder contains adhoc requests from the underwriting team to assist with simple analyses of data provided by companies during the quoting process.

## Contributors

Stakeholders: Gavin Spencer, Underwriters

Data Scientist: Alex McDougal


## Project Scope
- Analyze data sets shared by companies to provide underwriting insights.
- Ingest these datasets into prod_bronze

## Input Data
### Curia Cargo
Pharmaceutical company provided last few years of shipments. Includes origin/destination and value of goods.

<a href="https://docs.google.com/spreadsheets/d/1u4nwsXDoXhnO8VtOZ8bcwUhk6sVktQy0/edit?usp=share_link&ouid=109446331122486084223&rtpof=true&sd=true">Original Excel</a>
### Phillips Foods
Maryland crab / seafood company provided 2020 - 2022 of shipment data. Includes shipments of crab, tuna, and value added. Also includes temperature class, bills of lading, shipping company, sent and received dates, and possible indications of losses in the Notes column.

<a href="https://docs.google.com/spreadsheets/d/17RiJ6qWSFuudpU-InYtQFrnSPOf06vXq/edit?usp=share_link&ouid=109446331122486084223&rtpof=true&sd=true">Original Excel</a>
## Model
See subfolders for analysis  and table ingestion by company.

## Outputs
<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.curia_cargo_shipments">prod_bronze.curia_cargo_shipments</a>
<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.phillips_food_marine_shipments">prod_bronze.phillips_food_marine_shipments</a>

## Implementation

## Miscellaneous
