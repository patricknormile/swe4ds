# ARM Data Clean

The purpose of the ARM data clean is to match shipments with relevant claims. To do so, a few steps were applied

- Data cleaning to ensure the features of the data are as comparable as possible
- Turn comparable text & time features into numerical features
- Group similar shipments/claims together via preclustering (algorithm used here is OPTICS because of its flexibility)
- The next steps are to systematically classify shipment/claim pairs from the grouped clusters. The plan is to hand label a few and use active learning to improve on the result


The first few notebooks are exploring the data provided by ARM (00,01,02) and webscraping the entire claims data (03). 
(04, 05, 06) continue to clean the data & some parts of the notebooks are abondoned. (07) does the pre-clustering and saves the model & relevant artifacts.
(08) is where the modeling active learning model begins. 

Some changes may be necessary in the future, such as removing irrelevant claims (non UCC customers), since they won't have a shipment. Additionally, 
there may be reason to filter out claims based on their severity since some records in the portal are not really claims (though they are important).
Lastly, I used an epsilon of 0.17__ which may be too high, 0.1666 had more outliers but more distinct clusters. With the higher epsilon, there is a giant cluster 3 that may not be ideal. 

<img width="878" alt="Screen Shot 2022-07-01 at 4 24 23 PM" src="https://user-images.githubusercontent.com/69253025/178847338-9249e448-09d8-4ac9-8f9a-72b08365c02a.png">
