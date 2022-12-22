# Lineage POC
### 2022-10-26

## Contributors

Stakeholders:  Ben Hubbard, Julie Mcpherson, Gavin Spencer

Data Scientist: Alex McDougal, Patrick Normile

## Project Scope

OKRs
- Explore the initial Lineage data share to understand what is possible with the Lineage dataset.
- Provide the insurance team with a few example risk assessments and suggested premium discounts using the Lineage data.

<a href="https://drive.google.com/drive/folders/1RLTfxeGHRNVzUBIs7go3WK_P3QzFRQjg?usp=sharing">Drive Folder</a>

 <a href="https://docs.google.com/document/d/1ZKOlE9-C-wsn9HDhjbISQXCh3ur0QyebG4cNccXKv_U/edit?usp=sharing">Project Plan / Notes</a>

## Input Data

 Data share provided as csvs from Lineage. Ingested into prod_bronze in the folder ingest_data.

- prod_bronze.lineage_inventory: Shipment data from a subset of their warehouses. One row per shipment. Includes text product description, number of pallets, and incoming probe temperature of shipment.
- prod_bronze.lineage_facility: One row per unique warehouse. Includes warehouse location and general description of type of warehouse. 
- prod_bronze.lineage_device_data: Temperature readings from sensors in several of their warehouses.
- Statement of Value / COPE
## Model
We performed general EDA and created a sample collection of potential data outputs from the Lineage data.
Overall conclusions:

- The device data temperature readings are inconsistently distributed between warehouses and do not appear helpful for assessing risk. See poc/03-temp-recorder-investigations
- COPE data is not easily joined to the other Lineage data. Additionally, the value estimates are based on insured value not actual value. Therefore, they can't be used to estimate the value of shipments in the Lineage inventory data. (see poc/05-poc-customer-stats, section Statement of Value)
- We calculated overall statistics per customer and per warehouse in poc/04-customer-investigations and poc/04a-customer-stats-continued
- We created a sample estimate of loss reduction due to dwell times and fraction of goods in CAT zones in poc/05-poc-customer-stats (section Risk Reduction especially).
  - There was an attempt to calculate a gross premium reduction for customers in the next section (Premiums) but this exercise was ultimately not used because we couldn't estimate the value of shipments.

The remainder of the notebooks after 05 are explorations that were done after our initial presentation to Lineage in August 2022. They are generally precursors to phase 1.

## Outputs

<a href="https://docs.google.com/document/d/1sYWvh0tKtvep80PuNmUX7wSOly4oFvAdDaR11p7NT5s/edit?usp=share_link">General Conclusions</a>

<a href="https://docs.google.com/spreadsheets/d/1fGFmJVjOfM3yzBTPUGq5Tdeiu1lc5mM1CvpaBj8pNvQ/edit?usp=share_link">Overview of Risks and Dwell Times</a>

<a href="https://docs.google.com/presentation/d/1tnpzh6VbtT82HVnYZx_PZEYtqygliUp2a-pEV3g7J4Y/edit?usp=share_link">Final Presentation</a>


## Implementation

This was an initial exploration. Implementation starts in phase1, see README in that folder.