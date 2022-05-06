# Carrier A&M Model for Pricing Load Loss Guarantee (LLG)

## Define the problem

This product is designed third party haulers who purchase Carrier reefers to haul perishable goods for other companies. We assume these haulers have 
Cargo Legal Liability (CLL) Insurance, but that coverage typically won't pay claims in the event of perished goods due to equipment malfunction. 
That puts the hauler at risk of losses to equipment malfunction that is out of their control, so LLG coverage is designed to bridge that gap in coverage.


## Current Solutions (May 4, 2022)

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
