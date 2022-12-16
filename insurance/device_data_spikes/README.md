# Device Data Spikes
### 2022-11-28

## Contributors

Stakeholders:  Mike Cantrell

Data Scientist: Alex McDougal

## Project Scope

<b>Deliverables</b>
- Identification of data spikes in cold chain shipment context data. 
- Analysis of correlations between spikes and temperature excursions.
- Generation of insurance / risk management conclusions.
- Documentation of findings. 
- Suggestions for future work.

<a href="https://docs.google.com/document/d/1Cy1DJDWEz9mWZTBVckt6MKqznHYnkCLmwyKJeYXyy9s/edit?usp=sharing">Scope Document</a>

## Input Data
I used prod-silver tables of our device data: 
- <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.shipment">shipment</a>
- <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.company">company</a>
- <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.temp_excursion_insurance">temp_excursion_insurance</a>
- <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.device_profile_shipment">device_profile_shipment</a>
- <a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.shipment_device">shipment_device</a>

See section "Correlation with Alarms" in 01-EDA for the query used to gather data for modeling.

Data was restricted to the following:
- Companies in the Cold Chain market
- Shipments with the has_stopped and has_data flags
- Profile type cannot be test or null 
  - We want to make sure that the customer has actually set up their device to be receiving accurate alarms
- Removed alarms the occur in the first 10 minutes of a shipment.
- Excluded shipments with multiple devices. These are legitimate but it could bias the dataset because these will have the same shipment overall characteristics.

After this filtering, the categorical features were one hot encoded.

Final list of features: duration_days, goods_category, profile_type, arrival_year, arrival_month, departure_year, departure_month, conveyance_1, origin_country (used in chi-sq), destination_country (used in chi-sq).


## Model
I took two main approaches to studying the correlation between device context data and excursions: statistical testing and training a simple predictive model.

### Statistical Tests
- Correlations between the alarm boolean and all other input features. I observed correlations of alarm with departure_year, arrival_year, conveyance_air, conveyance_truck, goods_cat_other, goods_cat_seafood. Need further tests to confirm since these are pretty low correlations.
- Two sample chi-squared tests of each categorical feature, split into two populations: alarm and no alarm. The null hypothesis for these tests is that the categorical variable is independent of the number of alarms. The test rejected the null hypothesis for all categories with high confidence. However, I believe this is because the sample size is too large for the p-value to be meaningful. See <a href="https://www.researchgate.net/publication/270504262_Too_Big_to_Fail_Large_Samples_and_the_p-Value_Problem"> this paper</a> for a discussion of this problem. 
- Monte Carlo estimation of the rate of occurrence of each category for the alarm and no-alarm populations. This method is not sensitive to the sample size because larger sample sizes will have smaller confidence intervals. The method here is to draw random subsamples of data from the dataset and calculate the rate of each feature for the alarm and no-alarm populations. Then I can construct confidence intervals for each rate based on these randomly sampled rates. If the confidence intervals for the alarm and no-alarm populations intersect, then we can deduce that this feature is independent of the number of alarms.
  - Results from this analysis show that all features are dependent on number of alarms except for profile_type_live, goods_cat_Unknown, goods_cat_Dairy, conveyance_1_air. 
  - So it may actually be that the chi-squared test was not as affected by sample size as I initially suspected. However, this test is still more robust to sample size so it's a good confirmation. This test also gives more information about how the two populations differ by providing a median and 99.9% confidence range for both populations.

### Predictive Model
I trained an xgboost model using all input features and the alarm boolean as the target. I split the data into train and test sets and undersampled the majority class in the training set to balance the data. 

This model is meant to be a quick test to confirm the results of the statistical tests. Therefore, I did not do any hyperparameters tuning or more sophisticated methods of rebalancing the training dataset.

Even with balancing the training set, the model performed much better for the majority class (alarms) than for the minority class (no alarms). Here is the classification report on the test set:

              precision    recall  f1-score   support

           0       0.50      0.68      0.58        38
           1       0.87      0.76      0.81       109

    accuracy                           0.74       147
    macro avg      0.69      0.72      0.70       147
    weighted avg   0.78      0.74      0.75       147

I calculated feature importances using Shap values calculated from the test set. Here's a plot of the feature importances:
![Shap values](Screen Shot 2022-12-16 at 1.55.59 PM.png)

### Overall Conclusions
- Model conclusions:
  - Alarms are more likely for trucks, departure in later months, arrival year more recent, profile type frozen, ocean marine conveyance, departure year more recent.
- Monte Carlo conclusions:
  - Alarms have higher occurrences of ocean marine,  truck, frozen seafood (slight), other cat, produce (slight),  fresh profile, frozen profile
- In general - a pretty good agreement between the model and monte carlo simulation!

## Outputs
<a href="https://docs.google.com/presentation/d/1HTbJFvVcTp60r0o0XOW5LH4gU32z_D3we9H3tDnvLlQ/edit?usp=sharing">Presentation</a> of key results shared with marketing and underwriting.

## Recommendations for Future Work
**Main Next Step**
- Develop this work into a full loss rate analysis. This could lead to developing a technical rate for conveyance or for profile type. 

**Smaller things to address**
- Further exploration of why there is a correlation between recent years and alarms.
- Look at loss rates in more detail on a per-conveyance basis. E.g., what is driving the truck loss rate specifically?
- Work to disentangle conveyance = ocean marine and frozen profile. These two are correlated and so it's unclear which of the two is driving the higher alarm rates with both.
- Set our own internal max and min temperatures for shipments based on the commodity type. This way we don't have to rely on customer set temperatures, which can vary widely in reliability.
- Use a better score than a boolean alarm feature. If we define our own min and max temperatures, we can get a more accurate elapsed alarm time, for example. 
