# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

import matplotlib.ticker as mtick
data = sql('select * from prod_silver.arm_chile_peru_lhf_predictions').toPandas()
def insight_output(products, regions, df = data) : 
    """
    products can be list of str, str, or None
    regions can be list of str, str, or None
    at least one of products/regions must be not None
    
    function creates data using create_data_sets
    & plots outputs 
    """
    namecol = 'predicted loss rate'
    df[namecol] = df['predicted_loss_rate']
    df = df[df['pod_region'].isin(regions)]
    df['direct'] = df['direct_or_transhipment'].replace({0:'N',1:'Y'})
    df['pod region'] = df['pod_region']
    if isinstance(products, list) : 
        nrows = len(products) 
    else : 
        nrows = 1
        products = [products]
    df = df[df['product'].isin(products)]
    fig, axs = plt.subplots(nrows = nrows, ncols=5, figsize=(25,6*nrows)) 
    for rowid, prod in zip(range(nrows), products) : 
        plot_df = df[df['product']==prod]
        if nrows == 1 :
            axs[0].set_title(f"{prod} loss rate")
            axs[0].tick_params(axis='x',labelrotation=45)
            sns.boxplot(data=plot_df, y=namecol,x='pod region', ax=axs[0],showfliers = False,showcaps=False)
            axs[0].tick_params(axis='x',labelrotation=45)
            axs[0].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
            for idx, hue in enumerate(['container_40ft','container_type','atmosphere_control','direct'], 1) :
                axs[idx].set_title(f"{prod} loss rate by {hue}")
                axs[idx].tick_params(axis='x',labelrotation=45)
                sns.boxplot(data=plot_df, y=namecol,x='pod region', hue=hue, ax=axs[idx],showfliers = False,showcaps=False)
                axs[idx].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
        else : 
            axs[rowid, 0].set_title(f"{prod} loss rate")
            sns.boxplot(data=plot_df, y=namecol,x='pod region', ax=axs[rowid, 0],showfliers = False,showcaps=False)
            axs[rowid,0].tick_params(axis='x',labelrotation=45)
            axs[rowid, 0].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
            for idx, hue in enumerate(['container_40ft','container_type','atmosphere_control','direct'], 1) :
                axs[rowid, idx].set_title(f"{prod} loss rate by {hue}")
                axs[rowid,idx].tick_params(axis='x',labelrotation=45)
                sns.boxplot(data=plot_df, y=namecol,x='pod region', hue=hue, ax=axs[rowid, idx],showfliers = False,showcaps=False)
                axs[rowid, idx].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
    plt.tight_layout()
    plt.show()
    # add scatter plot
    plt.figure()
    df['departure date (month)'] = np.mod((((data['pol_etd'].dt.week -1) / 52.) + (data['pol_etd'].dt.day_of_week / 7. / 52.))*12,12)+1
    sns.scatterplot(data=df.sample(len(df)),x='departure date (month)',y=namecol,hue='product')
    #plt.xticks(rotation=45)
    plt.show()

# COMMAND ----------

insight_output(['grape','blueberry','pineapple'],['Europe','USA East Coast','Middle East'])

# COMMAND ----------

insight_output('cherry',['Europe','Asia','USA East Coast','USA West Coast'])

# COMMAND ----------

insight_output(['kiwifruit','pineapple','blueberry'],['Europe','USA West Coast','Oceania','Canada West Coast'])
