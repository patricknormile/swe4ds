# Databricks notebook source
# MAGIC %md
# MAGIC # ML 101
# MAGIC Slides can be found <a href="https://docs.google.com/presentation/d/1RfBgUxZl5eM1oH9AW2mznLkdwC3teoXe9-gmQroEwW8/edit#slide=id.p">here</a>
# MAGIC 
# MAGIC Presentation folder <a href="https://drive.google.com/drive/folders/1hb0VtYjVFMYCRWho5ptDEDtw0O9ZZeA2">here</a>
# MAGIC 
# MAGIC Savefig commands commented for databricks environment. Uncomment to save fig if using jupyter notebook or local environment.

# COMMAND ----------

# MAGIC %md
# MAGIC # Balanced Classification

# COMMAND ----------

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from matplotlib.colors import LinearSegmentedColormap
from ml_101_utils import *
from sklearn.metrics import accuracy_score


data_0 = generate_data(40, 40, 1, 4, 2, -1, 0.5,0.75,0.5,1,1215)

plt.figure(figsize=(5, 5))
plt.scatter(data_0.x, data_0.y, alpha=1, c=data_0.classification)
#plt.savefig('graphs/fig00_initial_classification.png')
plt.title("What is the 'best' split between these two sets?")
plt.show()

# COMMAND ----------

plt.figure()
plt.title('straight line')
plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
LogisticRegression, 
random_state=2929)
#plt.savefig('graphs/fig01_linear_boundary.png')
plt.show()
plt.figure()
plt.title('multiple straight, perpendicular lines')
plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
DecisionTreeClassifier, 
min_samples_leaf=2,
max_depth=5,random_state=2929)
#plt.savefig('graphs/fig02_tree_boundary.png')
plt.show()
plt.figure()
plt.title('disk')
plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
GaussianNB, 
)
#plt.savefig('graphs/fig03_curvedarc_boundary.png')
plt.show()
plt.figure()
plt.title('squiggle')
plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
KNeighborsClassifier, 
n_neighbors=3)
#plt.savefig('graphs/fig04_squiggle_boundary.png')
plt.show()




# COMMAND ----------

data1 = generate_data(80, 80, 1.7, 3.1, 1.2, -0.3, 0.59,0.55,0.5,1.2,9809802)

plt.figure()
plt.title('straight line')
_,mlr = plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
LogisticRegression, 
random_state=2929)
plt.scatter(data1['x'],data1['y'],c=data1['classification'],alpha=0.9, cmap='gnuplot')
data1['pred_lr'] = mlr.predict(data1.iloc[:,:2])
acc = accuracy_score(data1['classification'],data1['pred_lr'])
plt.text(5,4, f"Accuracy : {round(acc*100,1)}%")
#plt.savefig('graphs/fig05_linear_boundary_new_data.png')
plt.show()

plt.figure()
plt.title('multiple straight, perpendicular lines')
_,mdt=plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
DecisionTreeClassifier, 
min_samples_leaf=2,
max_depth=5,random_state=2929)
plt.scatter(data1['x'],data1['y'],c=data1['classification'],alpha=0.9, cmap='gnuplot')
data1['pred_dt'] = mdt.predict(data1.iloc[:,:2])
acc = accuracy_score(data1['classification'],data1['pred_dt'])
plt.text(5,4, f"Accuracy : {round(acc*100,1)}%")
#plt.savefig('graphs/fig06_tree_boundary_new_data.png')
plt.show()

plt.figure()
plt.title('disk')
_,mnb=plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
GaussianNB, 
)
plt.scatter(data1['x'],data1['y'],c=data1['classification'],alpha=0.9, cmap='gnuplot')
data1['pred_nb'] = mnb.predict(data1.iloc[:,:2])
acc = accuracy_score(data1['classification'],data1['pred_nb'])
plt.text(5,4, f"Accuracy : {round(acc*100,1)}%")
#plt.savefig('graphs/fig07_curvedarc_boundary_new_data.png')
plt.show()

plt.figure()
plt.title('squiggle')
_,mkn=plot_decision_boundaries(data_0.iloc[:,:-1],
data_0.iloc[:,-1],
KNeighborsClassifier, 
n_neighbors=3)
plt.scatter(data1['x'],data1['y'],c=data1['classification'],alpha=0.9, cmap='gnuplot')
data1['pred_kn'] = mkn.predict(data1.iloc[:,:2])
acc = accuracy_score(data1['classification'],data1['pred_kn'])
plt.text(5,4, f"Accuracy : {round(acc*100,1)}%")
#plt.savefig('graphs/fig08_squiggle_boundary_new_data.png')
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Imbalanced Classification
# MAGIC 
# MAGIC And probabilities

# COMMAND ----------

data_imb = generate_data(150, 25, 1, 1, 0, -1, 0.5,1.5,0.9,1,)
plt.figure(figsize=(5, 5))
plt.scatter(data_imb.x, data_imb.y, alpha=1, c=data_imb.classification)
plt.title("What is the 'best' split between these two sets?")
#plt.savefig('graphs/fig09_initial_imbalanced_overlap.png')
plt.show()

# COMMAND ----------

plt.figure()
plt.title('probability regions, curved')
_,msv=plot_decision_boundaries_proba(data_imb.iloc[:,:-1],
data_imb.iloc[:,-1],
SVC, 
alpha=1,probability=True,
C=0.0002)
#plt.savefig('graphs/fig10_imbalanced_overlap_regions_curve.png',bbox_inches='tight',)
plt.show()
plt.figure()
plt.title('probability regions, linear')
_,msv=plot_decision_boundaries_proba(data_imb.iloc[:,:-1],
data_imb.iloc[:,-1],
LogisticRegression, 
alpha=1,
C=0.2)
#plt.savefig('graphs/fig11_imbalanced_overlap_regions_line.png',bbox_inches='tight',)
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Regression

# COMMAND ----------

df=generate_regression_data(lambda x : np.exp(0.6*x), 0.9)
plt.scatter(df['x'],df['y'],marker='.',)
plt.title("What is the 'line of best fit'?")
#plt.savefig('graphs/fig12_regression_open.png')
plt.show()

# COMMAND ----------

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import r2_score
pf = PolynomialFeatures()
x_new = pf.fit_transform(df['x'].values.reshape(-1,1))
_,lin=plot_regression_fit(df['x'],df['y'],LinearRegression)
plt.title('Straight Line of best fit')
r2 = r2_score(df['y'],lin.predict(df['x'].values.reshape(-1,1)))
plt.text(-4,10,f"R^2: {round(r2,3)}")
#plt.savefig('graphs/fig13_linear_regression.png')
plt.show()


# COMMAND ----------

_,tre=plot_regression_fit(df['x'], df['y'],DecisionTreeRegressor,min_samples_split=10,min_samples_leaf=5,max_depth=3)
plt.title('Jagged line of best fit')
r2=r2_score(df['y'],tre.predict(df['x'].values.reshape(-1,1)))
plt.text(-4,10,f"R^2: {round(r2,3)}")
#plt.savefig('graphs/fig14_jagged_regression.png')
plt.show()

# COMMAND ----------

from sklearn.neural_network import MLPRegressor
_,nn=plot_regression_fit(df['x'], df['y'],MLPRegressor,hidden_layer_sizes=(10,5),random_state=298398)
plt.title('Curved line of best fit')
r2=r2_score(df['y'],nn.predict(df['x'].values.reshape(-1,1)))
plt.text(-4,10,f"R^2: {round(r2,3)}")
#plt.savefig('graphs/fig15_smooth_regression.png')
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Unsupervised Learning
# MAGIC 
# MAGIC Not going to dive into unsupervised learning

# COMMAND ----------

# MAGIC %md
# MAGIC # Supplemental Graphs

# COMMAND ----------

plt.pie([0.07,0.93])
plt.legend(['Machine Learning','Not Machine Learning'], bbox_to_anchor=[0.86,0])
plt.title("How a data scientist spends their time")
#plt.savefig('graphs/fig16_time_dist.png')
plt.show()

# COMMAND ----------


