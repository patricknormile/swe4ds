# Databricks notebook source
import matplotlib.ticker as mtick
def create_data_with_unknowns(product=None, region=None, equipo=None, atmosfera=None, direct=None, time=None,
                             n_samples=1000) :
    """
    create dataset with relatively representative distribution of unknown features
    assumes independence of unknown features
    you could super speed this thing up
    """
    assert product is not None or region is not None
    if product is not None : 
        product_df = match_pd_big[match_pd_big['product']==product]
    else : 
        product_df = match_pd_big.copy()
    if region is not None : 
        region_df = match_pd_big[match_pd_big['Region_POD']==region]
    else : 
        region_df = match_pd_big.copy()
    prod_reg_df = match_pd_big[(match_pd_big['product']==product)&(match_pd_big['Region_POD']==region)]
    dfs = []
    if equipo is None : 
        equipo_sample = product_df['Equipo'].sample(n_samples, replace=True).values
    else :
        equipo_sample = np.array([equipo]*n_samples)
    if atmosfera is None : 
        atmosfera_sample = product_df['Atmosfera'].sample(n_samples, replace=True).values
    else : 
        atmosfera_sample = np.array([atmosfera]*n_samples)
    if direct is None : 
        direct_sample = region_df['direct'].sample(n_samples, replace=True).values
    else : 
        direct_sample = np.array([direct]*n_samples)
    if time is None : 
        time_sample = product_df['POD_ETA'].sample(n_samples, replace=True).values
    else : 
        time_sample = np.array([time]*n_samples)
    if region is None : 
        region_use = product_df['Region_POD'].sample(n_samples, replace=True).values
    else : 
        region_use = np.array([region]*n_samples)
    if product is None : 
        product_use = region_df['product'].sample(n_samples, replace=True).values
    else : 
        product_use = np.array([product]*n_samples)
    
    data_func = pd.concat([create_data(*x) for x in zip(product_use, region_use, equipo_sample, atmosfera_sample, direct_sample, time_sample)],
                         axis=0)
    return data_func

def create_data_sets(products=None, regions=None, equipo=None, atmosfera=None, direct=None, time=None,
                             n_samples=1000) :
    """
    take in a list or single value for products & regions
    """
    if isinstance(regions, list) and len(regions) > 1 : 
        n_samples_use = int(np.ceil(n_samples / len(regions)))
    else :
        n_samples_use = n_samples
    if isinstance(products, list) and len(products) >= 1 : 
        if regions is None : 
            data = [create_data_with_unknowns(product, regions, equipo, atmosfera, direct, time,
                                             n_samples_use)
                   for product in products]
        elif isinstance(regions, list) and len(regions) >= 1 : 
            data = [create_data_with_unknowns(product, region, equipo, atmosfera, direct, time,
                                             n_samples_use)
                    for region in regions
                   for product in products]
        else : 
            if isinstance(regions, str) : 
                region = regions
            else : 
                region = None
            data = [create_data_with_unknowns(product, region, equipo, atmosfera, direct, time,
                                             n_samples_use)
                   for product in products]
    elif isinstance(products, str) : 
        if regions is None : 
            data = [create_data_with_unknowns(products, regions, equipo, atmosfera, direct, time,
                                             n_samples_use)]
        elif isinstance(regions, list) and len(regions) >= 1 : 
            data = [create_data_with_unknowns(products, region, equipo, atmosfera, direct, time,
                                             n_samples_use) for region in regions]
        else : 
            if isinstance(regions, str) : 
                region = regions
            else : 
                region = None
            data = [create_data_with_unknowns(products, region, equipo, atmosfera, direct, time,
                                             n_samples_use)]
    data_out = pd.concat([pd.DataFrame()] + data, axis=0)
    return data_out

def insight_summary(products, regions, df=None) :
    """
    print out a summary
    """
    if df is None :         
        df = create_data_sets(products, regions) 
        df['pred_tree']=gbrt_model.predict(df)
        df['pred_nn'] = nn_model.predict(processor.transform(df))
        df['prediction'] = (df['pred_tree'] + df['pred_nn'])/2.
    if not isinstance(products, list) : 
        products = [products]
    for prod in products :
        proddf = df[df['product']==prod]
        out = proddf.groupby('Region_POD').agg(
            average_loss_rate = pd.NamedAgg('prediction',np.mean),
            median_loss_rate = pd.NamedAgg('prediction',np.median),
            pctl_90_loss_rate = pd.NamedAgg('prediction',lambda x : np.percentile(x, 90)),
            # per 1k
        )
        out['average_loss_per_1k'] = out['average_loss_rate']*1000
        out['median_loss_per_1k'] = out['median_loss_rate']*1000
        out['pctl_90_loss_per_1k'] = out['pctl_90_loss_rate']*1000
        print(prod)
        print(out)
        print('='*80)
        print('\n'*2)

def insight_output(products, regions) : 
    """
    products can be list of str, str, or None
    regions can be list of str, str, or None
    at least one of products/regions must be not None
    
    function creates data using create_data_sets
    & plots outputs 
    """
    
    df = create_data_sets(products, regions) 
    df['pred_tree']=gbrt_model.predict(df)
    df['pred_nn'] = nn_model.predict(processor.transform(df))
    df['prediction'] = (df['pred_tree'] + df['pred_nn'])/2.
    insight_summary(products,regions,df)
    df['loss rate'] = df['prediction']
    if isinstance(products, list) : 
        nrows = len(products) 
    else : 
        nrows = 1
        products = [products]
    fig, axs = plt.subplots(nrows = nrows, ncols=4, figsize=(25,6*nrows)) 
    for rowid, prod in zip(range(nrows), products) : 
        plot_df = df[df['product']==prod]
        if nrows == 1 :
            axs[0].set_title(f"{prod} loss rate")
            axs[0].tick_params(axis='x',labelrotation=45)
            sns.boxplot(data=plot_df, y='loss rate',x='Region_POD', ax=axs[0],showfliers = False,showcaps=False)
            axs[0].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
            for idx, hue in enumerate(['Equipo','Atmosfera','direct'], 1) :
                axs[idx].set_title(f"{prod} loss rate by {hue}")
                axs[idx].tick_params(axis='x',labelrotation=45)
                sns.boxplot(data=plot_df, y='loss rate',x='Region_POD', hue=hue, ax=axs[idx],showfliers = False,showcaps=False)
                axs[idx].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
        else : 
            axs[rowid, 0].set_title(f"{prod} loss rate")
            sns.boxplot(data=plot_df, y='loss rate',x='Region_POD', ax=axs[rowid, 0],showfliers = False,showcaps=False)
            axs[rowid, 0].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
            for idx, hue in enumerate(['Equipo','Atmosfera','direct'], 1) :
                axs[rowid, idx].set_title(f"{prod} loss rate by {hue}")
                axs[rowid,idx].tick_params(axis='x',labelrotation=45)
                sns.boxplot(data=plot_df, y='loss rate',x='Region_POD', hue=hue, ax=axs[rowid, idx],showfliers = False,showcaps=False)
                axs[rowid, idx].yaxis.set_major_formatter(mtick.PercentFormatter(1.))
    plt.tight_layout()
    plt.show()
    # add scatter plot
    plt.figure()
    sns.scatterplot(data=df.sample(len(df)),x='POD_ETA',y='loss rate',hue='product')
    plt.show()
    
def pricing_claims_range(products, regions, average_shipment_size, annual_shipment_volume,df = None) : 
    """
    estimate a range of claims 
    """
    if df is None : 
        df = create_data_sets(products, regions)
        df['pred_tree']=gbrt_model.predict(df)
        df['pred_nn'] = nn_model.predict(processor.transform(df))
        df['prediction'] = (df['pred_tree'] + df['pred_nn'])/2.
    est_shipments = int(round(annual_shipment_volume / average_shipment_size,0))
    gbdf = df.groupby(['product','Region_POD']).agg(
        average_claims_rate = pd.NamedAgg('prediction',np.mean),
        median_claims_rate = pd.NamedAgg('prediction',np.median),
        pctl_5_claims_rate = pd.NamedAgg('prediction',lambda x : np.percentile(x, 5)),
        pctl_95_claims_rate = pd.NamedAgg('prediction',lambda x : np.percentile(x, 95))        
    )
    gbdf['low_est_n'] = gbdf['pctl_5_claims_rate']*est_shipments
    gbdf['high_est_n'] = gbdf['pctl_95_claims_rate']*est_shipments
    return gbdf[['low_est_n','high_est_n']], est_shipments
    

def pricing_cost_range(products, regions, average_shipment_size, annual_shipment_volume,df = None) : 
    """
    estimate range of costs by average shipment size
    assumes total loss
    """
    gbdf, est_shipments = pricing_claims_range(products, regions, average_shipment_size, annual_shipment_volume,df)
    gbdf['low_est_claimcost'] = gbdf['low_est_n'] * annual_shipment_volume
    gbdf['high_est_claimcost'] = gbdf['high_est_n'] * annual_shipment_volume
    return gbdf, est_shipments
    

def pricing_premium_range(products, regions, average_shipment_size, annual_shipment_volume, loss_ratio, df = None) : 
    """
    add in premium based on loss ratio
    """
    gbdf,est_shipments = pricing_cost_range(products, regions, average_shipment_size, annual_shipment_volume,df)
    gbdf['low_est_premium'] = gbdf['low_est_claimcost'] / loss_ratio
    gbdf['high_est_premium'] = gbdf['high_est_claimcost'] / loss_ratio
    return gbdf,est_shipments
    
def pricing_input(
    products,
    regions,
    average_shipment_size,
    annual_shipment_volume,
    loss_ratio=0.7,
    )   :
    """
    Estimate a claims cost based on provided information, as well as ranges of costs
    """
    df = create_data_sets(products, regions, n_samples=2000) 
    df['pred_tree']=gbrt_model.predict(df)
    df['pred_nn'] = nn_model.predict(processor.transform(df))
    df['prediction'] = (df['pred_tree'] + df['pred_nn'])/2.
    premium, est_ships = pricing_premium_range(products,regions, average_shipment_size, annual_shipment_volume, loss_ratio, df)
    insight_output(products, regions)
    print("\n"*2)
    print('='*80)
    print(f"\nPremium ranges (90% confidence) based on estimated {est_ships} shipments over the course of a year (assumes total loss)\n")
    print(premium)
    
    
def plots(product:list, region) : 
    
    df=create_data_with_unknowns(product,region)
    df['pred_tree']=gbrt_model.predict(df)
    df['pred_nn'] = nn_model.predict(processor.transform(df))
    df['pred_ens'] = (df['pred_tree'] + df['pred_nn'])/2.
    #plt.boxplot(df[['pred_tree','pred_nn']],)
    #df_tree = df[['Region_POD','POD_ETA','pred_tree']]
    #df_tree.columns = ['Region_POD','POD_ETA','prediction']
    #df_tree['model']='gbrtree'
    #df_nn = df[['Region_POD','POD_ETA','pred_nn']]
    #df_nn.columns = ['Region_POD','POD_ETA','prediction']
    #df_nn['model'] = 'neural network'
    #df_bp = pd.concat([df_tree,df_nn],axis=0)
    sns.boxplot(data=df, y = 'pred_ens',x='Region_POD', )
    plt.xticks(rotation=45)
    plt.show()
    df2 = df.sample(len(df))
    #df_bp['hue'] = df_bp[['model','Region_POD']].apply(lambda x : ','.join(x), axis=1)
    sns.scatterplot(data=df,x='POD_ETA',y='pred_ens', hue='Region_POD',)
    plt.legend(bbox_to_anchor=(1,1))
    plt.show()    

