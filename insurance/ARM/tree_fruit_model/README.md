# ARM Pricing Model

Building a predictive model for pricing tree-fruit policies from Chile & Peru.

## Contributors

Stakeholders: Ben Hubbard, Julie McPherson, Connor McKim

Data Scientist: Patrick Normile


## Project Scope

<b>Motiviation</b> - Build a pricing model for annual cargo policies/shippers interest for tree fruit exporters in Chile/Peru (apples, cherries, blueberries, etc.)

<a href="https://docs.google.com/document/d/1cfWrXU9ufHGoAAe8w8GQ4SDz7nPZnOq4hR8ZpYZsyZs/edit">Project Plan for V1 model</a>

<a href="https://docs.google.com/presentation/d/1HNZx7fb-2KdTN7qV6e9JhrqlXI2gJsXMEnDdRyI0y7c/edit#slide=id.g15b177000a5_0_6">Documentation Slides</a>

## Input Data

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_match_df_consolidated">Consolidated table from data clean project</a>

Expanded table from data clean project

## Model

Frequency model - Poisson Regression using gradient boosted trees and a simple Neural Network with one hidden layer (to smooth out the predictions)

<a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/models/arm_treefruit_gbrt">Registered GBRT model</a>

<a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/models/arm_treefruit_nn">Registered NN model</a>

The severity model is in the folder enhancements.

## Outputs

<a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.arm_chile_peru_lhf_predictions">LHF predictions (silver)</a>

<a href="https://parsyl.cloud.looker.com/dashboards/46">Looker Dashboard (Low Hanging Fruit)</a>

## Code

<a href="https://github.com/parsyl/data-team/tree/dev/insurance/ARM/tree_fruit_model">This repo</a>

## Implementation

 - Resample w/ replacement for each product/destination pair 
   - Generate 1,000 samples of each other field (time, container, atmosphere) independently based on emperical distribution by fruit/destination
   - Store predictions in silver table
- Use Looker dashboard to view predicitons & risk factors (box plots)

## Miscellaneous

Credibility blending not performed at this time. Topic for future discussion. Disclaimer added to dashboard making users aware of potential lack of credibility. Credibility score per commodity added as chart as well. 

<b>Severity</b> - Severity component added as an enhancement in subfolder. 

![Validation Notes](https://user-images.githubusercontent.com/69253025/192392583-b024bb37-36a6-4bf9-9f4d-9046f0f98f60.png)
