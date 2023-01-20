# Carrier A&M Model for Pricing Load Loss Guarantee (LLG)

## Define the problem

This product is designed third party haulers who purchase Carrier reefers to haul perishable goods for other companies. We assume these haulers have 
Cargo Legal Liability (CLL) Insurance, but that coverage typically won't pay claims in the event of perished goods due to equipment malfunction. 
That puts the hauler at risk of losses to equipment malfunction that is out of their control, so LLG coverage is designed to bridge that gap in coverage.

## Current Solution (Sep 13, 2022)

Same as May 24, 2022 with two improvements:

 - New model mapping information and operational hours limits from carrier were included.
 - The factors were calculated as a average of ten uniformly distributed points across the age buckets, rather than the average of the results of the top and bottom of the bucket.
 
Model is <a href="https://docs.google.com/spreadsheets/d/1R0oNkpwpGWQKcekZzO4QOBiWnQw9Kg40/edit#gid=943493643">here</a> in an excel doc.

## Previous Solutions (May 24, 2022)

Based on feedback from insurance and the Carrier team, the model has transformed to a survival model predicting the likelihood of certain events happening over a year. There are three models involved

1. A survival model for 1 year failure. This is made by a Kaplan Meier estimator on the whole (445) set of assets. Failure is defined as 
 - Experiencing at least one mechanical alarm related to the compressor, evap, condensor
 - Followed by a shutdown alarm (30 or 31)
 - Excluding instances where there was a low fuel warning leading up to failure (note older models don't have fuel indicators)
 - A heat alarm while unit is shut-down
 - At least 12 hours long, ending at the end of the time series or when the power control mode is maintenence or remote
 - This should naturally be rate and it happens about 5% of the time. We expect many of those shut downs still to be cause by user error or not result in financial loss.

2. A classification model predicting if a segment will have a failure (highly imbalanced). The probabilities predicted from this model are used to change the rate up/down from the base probability given the model & age.
3. A financial pricing model to extraopolate the failure probabilities to 3 years, and pay claims to a 70% loss ratio where premium is collected up-front.

The classification model doesn't have the additional restriction that events have to be 12 hours or longer, just that the failure happens. This is to make the dataset slightly less imbalanced and capture features "leading up to" failure. 

#### *Improvements*
-Splitting long segments by change in set point temp (especially helpful for storage)
-Faster data transformation

#### *Future Improvements*
-MLFlow & hyperopt
-Chronological age (manufacture age) as feature
-Climate



## Previous Solutions (May 4, 2022)

Using data from ~500 A&M reefers, a predictive model was built to estimate the probability of a **Mechanical Failure Alarm** happening in the same segment as a **Temperature Alarm**.

Segments are defined as an adequate density of time series points occuring together (using DBSCAN). Outlier segments are discarded 
(based off the DBSCAN outlier cluster and heuristics for segments that are too long)

Predictive models are made based on *Model, Mechanical Age* and controlling for *Shipment Length*. 

Four models are made: 
1. Logistic regression with no interaction
2. XGBoost with no interaction
3. Logistic regression with interactions on model/age, model/length, and age/length
4. XGBoost with interactions on model/age, model/length, and age/length

The models perform similarly (highly unbalanced data set, overestimated probabilities) but do a better job than random guessing. 

#### Logistic Regression Models

For all reefer models, the probability decreases with age (potential survivorship bias)? Additionally, probability increases with duration of segment.

#### XGBoost Models

There is a "sweet spot" of mechanical age where the probability is lowest. Newer and older models have a higher probability of failure. 
Longer segments also have a higher probability of failure. 


## Future Improvements

- Incorporate a rules-based approach to creating segments in addition to time series clustering (check if SetTempPoint changed, EventType changed, etc.)
- Move data manipulation to pyspark for better scalability & speed
- Add chronological age for reefer as a feature based on model number & serial number
- Add climate as a feature (location, season)
- Incorporate more mlflow features, and use hyperopt rather than skopt so mlflow doesn't think the hyperparameter tuning is an sklearn experiment
