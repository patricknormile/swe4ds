# Fuzzy Feature Foundry

## User Guide

The Fuzzy Feature Foundry has a class `FuzzyCombiner` which you can use to compare and merge datasets by the following process:
  - Use `FuzzyCombiner` to compare datasets `data_1` and `data_2` accross a number of fields
  - Hand label a variety of good matches and non-matches
  - Train an active learning model to classify matches/non-matches
  - Use uncertainty sampling to hand label more potential matches to improve the active learner
  - Use the model to find the best match for rows in `data_1` to `data_2`

## Example

Suppose you have two datasets

<table>
  <tr>
    <th>id</th>
    <th>Name</th>
    <th>Category</th>
    <th>Date</th>
  </tr>
  <tr>
    <td>0</td>
    <td>society of agriculture growers ltd</td>
    <td>grapes</td>
    <td>2023-02-21</td>
  </tr>
  <tr>
    <td>1</td>
    <td>fruit export inc</td>
    <td>cherry</td>
    <td>2022-12-30</td>
  </tr>
</table>

and 


<table>
  <tr>
    <th>id</th>
    <th>exp_name</th>
    <th>category</th>
    <th>estimated_arrival_date</th>
  </tr>
  <tr>
    <td>0</td>
    <td>soc of agr grwrs ltda</td>
    <td>grapes</td>
    <td>2023-02-25</td>
  </tr>
  <tr>
    <td>1</td>
    <td>berry exporters</td>
    <td>grapefruit</td>
    <td>2023-01-03</td>
  </tr>
   <tr>
    <td>2</td>
    <td>fruit exporters inc</td>
    <td>blueberry</td>
    <td>2022-09-10</td>
  </tr>
  <tr>
    <td>3</td>
    <td>fruit exporters incorporated</td>
    <td>cherry</td>
    <td>2022-12-29</td>
  </tr>
</table>

To use the `FuzzyCombiner`, simply initialize the object with `fz = FuzzyCombiner(data_1, data_2)`.

`data_1` should be a smaller, subset dataset of `data_2` (claims that need to matched to shipments, for example - there can be many shipments without a claim, but each each claim should match to a shipment)

To add comparisons, use the `.compare` method. There are several comparison functions available. For text features, you can use `tfidf_cosine` to vectorize the text
and use cosine similarity. The function `tfidf_cosine` accepts `sklearn.feature_extraction.text.TfidfVectorizer` kwargs. For non-text features, you can use
`dummies_cosine` for categories (distance 0 if same category, 1 if different category) or `continuous_nearest_neighbors`. Each comparison function performs
a nearest neighbor match where the user can set the parameter `n_neighbors`. 

`fz.compare('Name', 'exp_name', 'name', 'tfidf_cosine',**kwargs)` will add the comparison
<table>
  <tr>
    <th>ids</th>
    <th>data_1_Name</th>
    <th>data_2_exp_name</th>
    <th>data_1_Name_data_2_exp_name</th>
  </tr>
  <tr>
    <td>(0, 0)</td>
    <td>society of agriculture growers ltd</td>
    <td>soc of agr grwrs ltda</td>
    <td>0.652019</td>
  </tr>
  <tr>
    <td>(0, 2)</td>  <td>society of agriculture growers ltd</td>           <td>fruit exporters inc</td>                     <td>0.950757</td>
  </tr>
  <tr>
    <td>(0, 3)</td>  <td>society of agriculture growers ltdd</td>           <td>fruit exporters incorporated</td>                     <td>0.966917</td>
  </tr>
  <tr>
    <td>(1, 1)</td>                    <td>fruit export inc</td>               <td>berry exporters</td>                     <td>0.767764</td>
  </tr>
   <td> (1, 2)</td>                      <td>fruit export inc</td>             <td>fruit exporters inc</td>                       <td>0.297448</td>  
  </tr>
  <tr>
  <td>(1, 3)</td>                    <td>fruit export inc</td>  <td>fruit exporters incorporated</td>                     <td>0.495531</td>
  </tr>
  </table>
  
 The field `data_1_Name_data_2_exp_name` contains the distances metrics between potential matches and can be used as a feature in your active learning model. 
 The learner will learn what tolerance is acceptable/unacceptable for matches/non-matches based on this string similarity, as well as the other fields
 you add to the comparison.
 
 For example, you may add `fz.compare('Category', 'category', 'category', 'dummies_cosine',**kwargs)` and
 `fz.compare('Date', 'estimated_arrival_time', 'date', 'continuous_nearest_neighbors',**kwargs)`
 
 By Compiling the evaluations with `fz.compile_evaluations()`, the combiner will produce an unlabeled dataset 
 
 <table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>data_1_Name</th>
      <th>data_2_exp_name</th>
      <th>data_1_Name_data_2_exp_name</th>
      <th>data_1_Category</th>
      <th>data_2_category</th>
      <th>data_1_Category_data_2_category</th>
      <th>data_1_Date</th>
      <th>data_2_estimated_arrival_time</th>
      <th>data_1_Date_data_2_estimated_arrival_time</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>(0, 0)</th>
      <td>society of agriculture growers ltd</td>
      <td>soc of agr grwrs ltda</td>
      <td>0.652019</td>
      <td>grapes</td>
      <td>grapes</td>
      <td>0.0</td>
      <td>738572</td>
      <td>738576</td>
      <td>4.0</td>
    </tr>
    <tr>
      <th>(0, 2)</th>
      <td>society of agriculture growers ltd</td>
      <td>fruit exporters inc</td>
      <td>0.950757</td>
      <td>grapes</td>
      <td>blueberry</td>
      <td>1.0</td>
      <td>738572</td>
      <td>738408</td>
      <td>164.0</td>
    </tr>
    <tr>
      <th>(1, 1)</th>
      <td>fruit export inc</td>
      <td>berry exporters</td>
      <td>0.767764</td>
      <td>cherry</td>
      <td>grapefruit</td>
      <td>1.0</td>
      <td>738519</td>
      <td>738523</td>
      <td>4.0</td>
    </tr>
    <tr>
      <th>(1, 2)</th>
      <td>fruit export inc</td>
      <td>fruit exporters inc</td>
      <td>0.297448</td>
      <td>cherry</td>
      <td>blueberry</td>
      <td>1.0</td>
      <td>738519</td>
      <td>738408</td>
      <td>111.0</td>
    </tr>
    <tr>
      <th>(1, 3)</th>
      <td>fruit export inc</td>
      <td>fruit exporters incorporated</td>
      <td>0.495531</td>
      <td>cherry</td>
      <td>cherry</td>
      <td>0.0</td>
      <td>738519</td>
      <td>738518</td>
      <td>1.0</td>
    </tr>
  </tbody>
</table>

The user can then label samples from this dataset, train a model, use active learning if desired to improve the model, and use the model to find the most likely match for each
item in `data_1`. For example, the most likely matches in this dataset may be `(0,0)` and `(1,3)`. The model will learn that distances closer to 0 are important for
each field, but will learn that `data_1_Name_data_2_exp_name` can stray from zero, while `data_1_Category_data_2_category` and 
`data_1_Date_data_2_estimated_arrival_time` must be closer to zero.

*in future - allow time distance to preserve negative/positive because it may be nice to distinguish if event in data_1 happened before data_2, for example if you have departure dates in data_1 and arrival dates in data_2*
