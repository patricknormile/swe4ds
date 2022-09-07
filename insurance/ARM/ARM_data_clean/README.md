# ARM Data Clean
### 2022-08-31

The purpose of teh ARM data clean is to match claims with their relevant shipments. To do so, a few seps were applied

- Data cleaning to ensure the features of the data are as comparable as possible
- Turn comparable text & time features into numerical features
- Group similar shipments/claims together via preclustering (algorithm used here is OPTICS because of its flexibility)
- Systematically classify claim/shipment pairs into match/not-match using an active learning approach on a small hand-labeled dataset (given by clustering)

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

A few models are used in this project. The modeling approach follows some of the techniques in <a href="https://www.cs.utexas.edu/~ml/papers/marlin-dissertation-06.pdf">Mikhail Yuryevich Bilenko's dissertation</a>

First, the claims & shipments were considered as one dataset. Next, similar entities are grouped together to help in hand-labeling matches. Next, active learning is used to model, increase the data-set, & improve reliability of predicted matches.  

### Pre-clustering

<a href="https://scikit-learn.org/stable/modules/generated/sklearn.cluster.OPTICS.html#sklearn.cluster.OPTICS">OPTICS</a> was used for the pre-clustering for its flexibility, hierarchical nature, & similarity to DBSCAN. The pre-clustering step was used to group similar claims & shipments based on their text features. The text features are derrived from POL, POD, Shipper, Vessel, Product. Additionally, the ETA distance was used as a feature. 

### Active Learning Models
Once several hand labeled examples were found, Active learning was used with SVM, Logistic Regression, and a single Decision Tree. The features these models used were the cosine-distance on the text features between a claim/shipment pair, plus the time distance. After the models were trained, the active learning step was used to generate uncertain predictions to improve the decision boundaries. After a few steps were performed, the model was applied to the whole dataset to predict matches. 



## Outputs

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.arm_match_df_consolidated">Match predictions</a>

## Code

Link to the GitHub repo folder for this project.

## Implementation

No implementation as of yet.

## Miscellaneous

<a href="https://www.databricks.com/blog/2020/01/16/better-machine-learning-through-active-learning.html">Active Learning Guide</a>



<img width="878" alt="Screen Shot 2022-07-01 at 4 24 23 PM" src="https://user-images.githubusercontent.com/69253025/178847338-9249e448-09d8-4ac9-8f9a-72b08365c02a.png">


mlflow experiements 
 - <a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/experiments/bfa4bc9e2c39459fa253496aa3e6f3ab">Active Learning bfa4bc9e2c39459fa253496aa3e6f3ab</a>
  - <a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/experiments/bfa4bc9e2c39459fa253496aa3e6f3ab/runs/87bc44166a1d4bdf95c56695c13ce006">SVM best model</a>
  - <a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/experiments/bfa4bc9e2c39459fa253496aa3e6f3ab/runs/447a45dbc6f64b6d897bb3ab42e4e556">Logistic Regression best model</a>
  - <a href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#mlflow/experiments/bfa4bc9e2c39459fa253496aa3e6f3ab/runs/00f9d3242d304ccb9a9e94c2c76ec9f9">Decision Tree best model</a>
