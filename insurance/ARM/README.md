# ARM 
### 2022-09-01

Data Clean

Tree Fruit Pricing Model

## Contributors

Stakeholders: Connor McKim, Ben Hubbard, Jose Quesada, Julie Mcpherson, Gavin Spencer

Data Scientist: Patrick Normile

Others as needed

## Project Scope

OKRs
- Deliver a pricing matrix for tree fruit
- Add 20,000 shipments with all required context data to data lakehouse

<a href="https://drive.google.com/drive/folders/1FAGrMTQsm7u-JCCrvFHEofIvMBajDGLz">Google Drive</a>

<a href="https://parsyl.atlassian.net/browse/DATA-341?atlOrigin=eyJpIjoiMDQyODVmZTY3NWZkNGIxYTk4N2RlOTZiOWI2OGFhYmUiLCJwIjoiaiJ9">Jira Ticket</a>

<a href="https://docs.google.com/document/d/1cfWrXU9ufHGoAAe8w8GQ4SDz7nPZnOq4hR8ZpYZsyZs/edit">Project Plan</a>

## Input Data

Input data came from flat file sources & HTML tables.

The shipments table was provided by ARM in <a href="https://docs.google.com/spreadsheets/d/1b2hD4LYOuP8jZXUXEgvIar6QPIi8oDMb/edit#gid=1714738136">excel</a>. Much of the data is in spanish and needed translation to English. This table represents all UCC customer shipments for the year 2021.

The claims & Client tables were scraped from ARM's web portal (along with supporting documentation). These span a larger timeline (2018-2022) and include more than just ARM's UCC customers (Tercero as well).

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_shipments_excel_source">Shipments Data Source</a>

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_clients_raw">Clients Table</a>

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_claims_web_basic_raw">Basic Claims Table</a>

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_claims_web_adtl_raw">Additional Claims Detail Table</a>

## Model

Models for data cleaning can be found under the ARM_data_clean folder

Models for pricing: TBD



## Outputs


## Code

Link to the GitHub repo folder for this project.

## Implementation

No implementation as of yet.

## Miscellaneous
