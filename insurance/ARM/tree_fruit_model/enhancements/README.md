# ARM Pricing Model Enhancements

Enhancements to the Low-Hanging Fruit frequency model.

1. Include confidence table for commodity levels, based on severity <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.arm_chile_peru_lhf_confidence">here</a>

2. Include statistics about probable cause of claim <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.arm_chile_peru_lhf_cause">here</a>

3. Include loss severity 

4. Analyze text in pdfs (exploratory, <a href="https://github.com/parsyl/data-team/pull/$./arm_01_pdf_reading">arm_01_pdf_reading</a>)

## Contributors

Stakeholders: Ben Hubbard, Julie McPherson, Connor McKim, Gavin Spencer

Data Scientist: Patrick Normile


## Project Scope

<b>Motiviation</b> - Build a pricing model for annual cargo policies/shippers interest for tree fruit exporters in Chile/Peru (apples, cherries, blueberries, etc.)

<a href="https://docs.google.com/document/d/1cfWrXU9ufHGoAAe8w8GQ4SDz7nPZnOq4hR8ZpYZsyZs/edit">Project Plan for V1 model</a>

<a href="https://docs.google.com/presentation/d/1HNZx7fb-2KdTN7qV6e9JhrqlXI2gJsXMEnDdRyI0y7c/edit#slide=id.g15b177000a5_0_6">Documentation Slides</a>

## Input Data

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_match_df_consolidated">Consolidated table from data clean project</a>

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_match_df_expanded">Expanded table from data clean project</a>

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_claims_complete_cleaned">Cleaned Claims</a> (for severity estimation)

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_chile_peru_lhf_shipment_size">Shipment Size</a> (from email)

Claims data is filtered to records with a positive claimed amount (MONTO_RECLAMADO) and status paid, recuperation, or finalized (denied). 


## Model

Severity model - Builds off of frequency model in parent folder. 

The model is a Gamma GLM that uses only the product as a predictor. Because of that, it has a pretty low R^2 score (~0.2) but it is farily accurate. 

A Gamma GLM is used so we can extract the gamma coefficients (alpha & theta) and use a formula to calculate expected claims with a deductible & limit present. 

The model implicitly assumes the only reason for a denial is the cost of the claim being lower than the deductible, which may overestimate losses.

## Outputs

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_chile_peru_lhf_loss_severity">Loss Severity Table (bronze)</a>

<a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.arm_chile_peru_lhf_technical_rate">Technical Rate (silver)</a>



## Code

this repo - lhf_01_severity_model for model development

<a href="https://dbt.data.parsyl.com/#!/model/model.parsyl">dbt</a> for table development

## Implementation

Looker dashboard where UW can select desired fields & return premium (tbd)

## Miscellaneous

### Resources
<a href="https://drive.google.com/file/d/17GBARhgYccKkTGy8J47wWdmW-E3OQkuz/view?usp=sharing">Klugman, Stuart et. al Loss Models; From Data to Decisions, 2nd Edition. John Wiley & Sons Inc., Hoboken, New Jersey, 2004</a>

<a href="https://dept.stat.lsa.umich.edu/~kshedden/Courses/Stat504/posts/glm/">GLM Resource</a>

<a href="https://www.statsmodels.org/stable/glm.html">Stasmodels GLM API</a>
