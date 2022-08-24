# Data Density Docs

# The Technical Stuff

## The [Data Density Dashboard](https://parsyl.cloud.looker.com/dashboards/35) makes use of two primary, large Explores, and three small, secondary Explores.

### Primary Explores
  * Shipment
    * The Shipment explore provides both context and temperature data around shipments, and is used to populate the following tiles:
      * Fully Qualified Shipment Count
      * Fully Qualified Shipments by Country
      * Cumulative Total of Fully Qualified Shipments by Month
      * Fully Qualified Shipments by Goods Category
      * Fully Qualified Shipments by Arrival Country
      * Insured Shipment Count (no other quals)
      * Count of Companies Insured by Parsyl
      * Cumulative Total of Insured Shipments Monthly
      * Cumulative Total of Insured Companies Monthly
  * Device Profile
    * The Device Profile explore provides basic storage context and temperature data, and surfaces device profile information so that users can characterize the profile types (categorized temperature ranges) assigned to varying storage assets. It is used to populate the following tiles:
      * Fully Qualified GH Assets
      * Fully Qualified Assets
      * Cumulative Total of Fully Qualified Storage Assets by Month
      * Fridge and Fridge/Freezer Make/Model Counts where Industry = Global Health

### Secondary Explores
  * Data Density Container Counts
    * This explore contains only one table that was created in dbt. This table counts the number of individual storage assets that have the level of required context data that is detailed in the "qual_level" column. This explore allows the creation of a funnel chart graph that shows, at a glance, which pieces of context data are missing from the most storage assets, and will therefore be the most impactful to prioritize. Note that this version of the storage asset context data funnel requires asset make and model to be populated. It is used to populate the following tile:
      * Data Density Container Counts Funnel (GH Applicable--has make/model)
  * Data Density Container Counts Non GH
    * This explore contains only one table that was created in dbt. This table counts the number of individual storage assets that have the level of required context data that is detailed in the "qual_level" column. This explore allows the creation of a funnel chart graph that shows, at a glance, which pieces of context data are missing from the most storage assets, and will therefore be the most impactful to prioritize. Note that this version of the storage asset context data funnel does not require asset make and model to be populated. It is used to populate the following tile:
      * Data Density Funnel for Storage--No Make/Model
  * Data Density Shipment Counts
    * This explore contains only one table that was created in dbt. This table counts the number of individual shipments that have the level of required context data that is detailed in the "qual_level" column. This explore allows the creation of a funnel chart graph that shows, at a glance, which pieces of context data are missing from the most shipments, and will therefore be the most impactful to prioritize. It is used to populate the following tile:
      * Shipment Data Density Funnel


# Interpretation Notes

### This dashboard makes heavy use of the phrase "Fully Qualified". This refers to shipments or storage assets that have all required context data. These pieces of required context data are detailed in text tiles within the dashboard itself, but are repeated here for posterity.

Shipments and storage assets that have all required context data, or shipments/storage assets that are "Fully Qualified", are much more useful for analytical and predictive work than shipments/storage assets that are not fully qualified. Prioritizing context data completeness improves Parsyl's analytical and predictive power as a data company, and improves our value to our customers.

#### Fully Qualified Shipment Data Requirements
  * Start and Stop time after Jan 1, 2018
  * An indication of whether the shipment's stop time was algorithmically adjusted to improve accuracy.
  * Origin and Destination populated (This means origin/destination have a lat/long based location populated in the shipment table)
  * Commodity (goods column is not null)
  * Global Health vs. Cold Chain industry indicator
  * Indication of whether or not the shipment is insured
  * Company association

#### Fully Qualified Storage Asset Data Requirements
  * Non-null temperature readings recorded in the data lake.
  * (for GH-marked asset tiles) Make and model populated.
  * Associated facility with a valid location populated.
  * Valid "created at" date.
  * Valid company association.
  * Valid temperature band (or device profile) as indicated by associated product profiles.
  * Weekly quality outcome indicator, derived from the [QBR](https://parsyl.cloud.looker.com/dashboards/23).

### This dashboard also breaks down "Fully Qualified" shipments by several other dimensions.

This allows for several potential lines of action to take place, each centered around making informed decisions regarding data analysis, model building, project planning, and prioritizing low-performing companies for improving their context data.

1. Analytical/data science users may make informed selections of dimensions to perform predictive/analytic work on. For example, data science users may choose to test a predictive algorithm on a company with a high level of fully qualified shipments in order to get the most accurate proof of concept possible.
2. Future projects that have been put off due to lack of data may have their readiness checked on this dashboard. For example, insurance stakeholders hoping to greenlight a project profiling the risk of seafood shipments may track the number of fully qualified shipments in the seafood goods category until it reaches a threshold appropriate for risk profile building. The specific threshold is not determined in this dashboard.
3. Some companies that ship at a high volume may be especially lacking in context data, and may be skewing overall context data completeness numbers. Low performers in context data completeness may be sussed out using the "Fully Qualified Shipments by Company" graph combined with the Company Name filter, and/or the cumulative total of Fully Qualified Shipments by Month graph combined with the Company Name filter, and those companies may be prioritized for further attention to their context data.
