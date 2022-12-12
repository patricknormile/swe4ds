# Databricks notebook source
# MAGIC %pip install black

# COMMAND ----------

# MAGIC %pip install tokenize-rt

# COMMAND ----------

# MAGIC %pip install statsmodels==0.13.5

# COMMAND ----------

# MAGIC %pip install scikit-learn==1.1.1

# COMMAND ----------

# MAGIC %run "../../arm_config"

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC # Model Estimating Produce Loss Severity
# MAGIC 
# MAGIC #### Goals :
# MAGIC   - Fix data issues for censored data (☑️ by filtering data)
# MAGIC   - Fit a gamma distribution model for fruit (☑️ GLM model)
# MAGIC   - Use formula to calculate loss with deductible/limit ()

# COMMAND ----------

# MAGIC %run "./lhf_zz_utility"

# COMMAND ----------

dbutils.widgets.dropdown("member", "ucc", ["ucc", "tercero", "all"])
membership = dbutils.widgets.get("member")

dataset = get_a_dataset(default_fields, dfalt, membership)
dataset[dataset["MONTO_RECLAMADO"] > 0]["product"].value_counts(), dataset[
    "product"
].value_counts()

# COMMAND ----------

bronze_path_root = "/dbfs/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal"
dataset[(dataset["MONTO_RECLAMADO"] == 0) & (dataset["product"] == "grape")]
c, s = 15, 2381

[
    public_url2("arm", f"client_{c}", f"siniestro_{s}", x.name)
    for x in dbutils.fs.ls(
        os.path.join(bronze_path_root[5:], f"client_{c}", f"siniestro_{s}")
    )
]

# COMMAND ----------

dataset[(dataset["product"] == "grape") & (dataset["MONTO_RECLAMADO"] > 0)][
    "MONTO_RECLAMADO"
].min()

# COMMAND ----------

plt.figure(figsize=(25, 15))
sns.scatterplot(
    data=dataset[(dataset["product"] == "grape") & (dataset["MONTO_RECLAMADO"] > 0)],
    x="MONTO_RECLAMADO",
    y="MONTO_RECUPERADO",
    hue="ESTADO",
)

# COMMAND ----------

plt.figure(figsize=(25, 15))
sns.histplot(
    data=dataset[
        (dataset["product"] == "apple")
        & (dataset["MONTO_RECLAMADO"] > 0)
        & (dataset["ESTADO"].isin(["Pagado", "Recupero", "Finalizado"]))
    ],
    x="MONTO_RECLAMADO",
    #   y='MONTO_RECUPERADO',
    hue="ESTADO",
    common_bins=False,
    common_norm=False,
    stat="proportion",
    alpha=0.55,
)
plt.show()

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Assume
# MAGIC Assume the finalized with non-zero amount represent the left censored values. They have small values. Plus the other statuses often have small values 

# COMMAND ----------

fruits = [
    "grape",
    "pineapple",
    "apple",
    "blueberry",
    "cherry",
    "citrus",
    "walnut",
    "avocado",
    "pear",
    "kiwifruit",
    "stone fruit",
    "plum",
    "mango",
]
dataset_model = dataset[
    (dataset["MONTO_RECLAMADO"] > 0)
    & (dataset["ESTADO"].isin(["Pagado", "Recupero", "Finalizado"]))
    & (dataset["product"].isin(fruits))
]
dataset_model

# COMMAND ----------

dataset_model[dataset_model['ESTADO']=='Finalizado'].shape[0] / dataset[dataset['ESTADO']=='Finalizado'].shape[0]

# COMMAND ----------

# MAGIC %md ## Model

# COMMAND ----------

import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.tools.tools import add_constant
from sklearn.model_selection import train_test_split
from sklearn.linear_model import (
    GammaRegressor,
    TweedieRegressor,
    LinearRegression,
    PoissonRegressor,
)
from sklearn.metrics import (
    mean_gamma_deviance,
    mean_squared_error,
    mean_tweedie_deviance,
)
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import RepeatedKFold
import mlflow
from hyperopt import fmin, hp, tpe, pyll
from hyperopt import SparkTrials, STATUS_OK, Trials
from functools import partial
from itertools import product

oh = OneHotEncoder(sparse=False, min_frequency=5)

df_train, df_test = train_test_split(
    dataset_model, test_size=0.33, random_state=9124784
)

X_train = oh.fit_transform(df_train[["product"]])
X_test = oh.transform(df_test[["product"]])

# X_train = np.concatenate((X_train, np.ones(len(X_train)).reshape(-1,1)),axis=1)
# X_test = np.concatenate((X_test, np.ones(len(X_test)).reshape(-1,1)),axis=1)
X_train = add_constant(X_train, prepend=True, has_constant="raise")
X_test = add_constant(X_test, prepend=True, has_constant="raise")
y_train, y_test = df_train["MONTO_RECLAMADO"].values, df_test["MONTO_RECLAMADO"].values

X_train_df = pd.DataFrame(X_train, columns=["const"] + [*oh.get_feature_names_out()])
X_test_df = pd.DataFrame(X_test, columns=["const"] + [*oh.get_feature_names_out()])

gammaglm = sm.GLM(
    endog=y_train,
    exog=X_train_df,
    family=sm.families.Gamma(link=sm.families.links.log()),
)
# apply slight regularization
model_reg = gammaglm.fit_regularized(
    alpha=0.003,
    maxiter=1000,
)
# fit without regularization so you can look at summary
model = gammaglm.fit(maxiter=1000)
print(gammaglm.scale)  # make sure predictions are the same too
print(mean_gamma_deviance(y_test, model_reg.predict(X_test_df)))
print(mean_gamma_deviance(y_test, model.predict(X_test_df)))
model.summary()

# COMMAND ----------

model_reg.params

# COMMAND ----------

y_pred = model_reg.predict(X_test_df)
mean_gamma_deviance(y_test, y_pred)
n = len([*oh.get_feature_names_out()])
data = pd.DataFrame(
    # np.concatenate(
    # (
    np.concatenate((np.ones(n).reshape(-1, 1), np.eye(n)), axis=1),
    # np.array([1. if i == 0 else 0. for i in range(n+1)]).ravel()
    #   ),
    #  axis=0
    # ),
    columns=["const"] + [*oh.get_feature_names_out()],
)
raw_cols = data.columns
data["prediction_regularized"] = model_reg.predict(data[raw_cols])
data["prediction_not"] = model.predict(data[raw_cols])
data

# COMMAND ----------

scale = model_reg.model.scale

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC # Gamma
# MAGIC Get gamma coefficients from expected value

# COMMAND ----------

data["product"] = oh.inverse_transform(data[raw_cols].drop("const", axis=1))
data["variance"] = data["prediction_regularized"] * np.power(scale, 2)
data
dist = gammaglm.get_distribution(
    model_reg.params,
    scale=scale,
    exog=data[raw_cols],
)
assert abs(1 / scale / dist.args[0] - 1) < 0.0000001
[
    x * dist.args[0] for x in dist.kwds["scale"]
]  # scale is theta, dist.args[0] is alpha (alpha * theta = mean)

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Formula
# MAGIC 
# MAGIC \\(E[X\wedge d] = \alpha\theta\Gamma(\alpha+1;d/\theta) + d(1-\Gamma(\alpha;d/\theta))\\) (double check if that is right)
# MAGIC 
# MAGIC where \\(\Gamma(x;t)\\) is the incomplete gamma function

# COMMAND ----------

from scipy.special import gammainc, gamma


def exp_d(alpha, theta, d):
    out = alpha * theta * gammainc(alpha + 1, d / theta) + d * (
        1 - gammainc(alpha, d / theta)
    )
    return out


[dist.args[0] * x - exp_d(dist.args[0], x, 5000) for x in dist.kwds["scale"]]

# COMMAND ----------

dbutils.widgets.dropdown("Upload Table", "n", ["y", "n"])

ded_lim_range = np.arange(5000, 255000, 5000)

data_baseline = data[["product", "prediction_regularized", "prediction_not"]]
data_baseline["alpha"] = dist.args[0]
data_baseline["theta"] = dist.kwds["scale"]
# TODO : add in other that is default values
dfs = []
for i, r in data_baseline.iterrows():
    fnc = partial(exp_d, r["alpha"], r["theta"])
    tarray = [*map(fnc, ded_lim_range)]
    tdf = pd.DataFrame(
        [*zip(ded_lim_range, tarray)], columns=["cap_value", "Exp_X_wedge_d"]
    )
    tdf[["product", "prediction_regularized", "prediction_not", "alpha", "theta"]] = r
    tdf = tdf[[*r.index] + ["cap_value", "Exp_X_wedge_d"]]  # reorder
    dfs.append(tdf)
pred_other = np.zeros(12)
pred_other[0] = 1.0
pred_other_reg = model_reg.predict(pred_other)[0]
pred_other_noreg = model.predict(pred_other)[0]
other_alpha = dist.args[0]
other_theta = np.exp(model_reg.params.const) * scale
other_df = pd.DataFrame(
    {
        "product": ["other" for i in range(len(ded_lim_range))],
        "prediction_regularized": [pred_other_reg for i in range(len(ded_lim_range))],
        "prediction_not": [pred_other_noreg for i in range(len(ded_lim_range))],
        "alpha": [other_alpha for i in range(len(ded_lim_range))],
        "theta": [other_theta for i in range(len(ded_lim_range))],
        "cap_value": ded_lim_range,
        "Exp_X_wedge_d": [
            *map(partial(exp_d, other_alpha, other_theta), ded_lim_range)
        ],
    }
)
dfs.append(other_df)

output_df = pd.concat(dfs, axis=0)
if dbutils.widgets.get("Upload Table") == "y":
    output_df_spark = spark.createDataFrame(output_df)
    (
        output_df_spark.write.format("delta")
        .mode("overwrite")
        .saveAsTable("prod_bronze.arm_chile_peru_lhf_loss_severity")
    )

# COMMAND ----------

# from lhf_zz_utility

predict_severity(output_df, "cherry", 5000, 190000)

# COMMAND ----------

output_df

# COMMAND ----------

# MAGIC %md # Save models

# COMMAND ----------

from dbenv import project_dir

sev_model_path = project_dir("arm/severity")
Path(sev_model_path).mkdir(exist_ok=True)

dbutils.widgets.dropdown("save models", "n", ["n", "y"])

if dbutils.widgets.get("save models") == "y":

    with open(
        os.path.join(project_dir("arm/severity"), "gammaglm.pickle"), "wb"
    ) as file:
        pickle.dump(gammaglm, file, protocol=pickle.HIGHEST_PROTOCOL)
    with open(
        os.path.join(
            project_dir("arm/severity"), "gammaglm_fitted_no_regularization.pickle"
        ),
        "wb",
    ) as file:
        pickle.dump(model, file, protocol=pickle.HIGHEST_PROTOCOL)
    with open(
        os.path.join(
            project_dir("arm/severity"), "gammaglm_fitted_regularization.pickle"
        ),
        "wb",
    ) as file:
        pickle.dump(model_reg, file, protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

# MAGIC %md # Check validity of predictions

# COMMAND ----------

df_test_validation = X_test_df.copy()
df_test_validation["product"] = oh.inverse_transform(X_test_df.iloc[:, 1:])
df_test_validation["prediction"] = model_reg.predict(X_test_df)
df_test_validation["prediction_no_regularization"] = model.predict(X_test_df)
df_test_validation["y_true"] = y_test


def product_hist(df=df_test_validation, product=None):
    fig, ax = plt.subplots(figsize=(14, 6))
    filter_df = df[df["product"] == product]
    ax.hist(filter_df["y_true"], alpha=0.6, density=True, color="black")
    ax.vlines(filter_df["prediction"].mean(), 0, 0.00004)
    plt.legend(["true", "prediction"])
    plt.title(product)
    plt.show()


product_hist(product="grape")
product_hist(product="citrus")
product_hist(product="blueberry")
product_hist(product="apple")
product_hist(product="avocado")

# COMMAND ----------

df_test_validation.groupby("product")[
    ["prediction", "y_true", "prediction_no_regularization"]
].mean()
