# Databricks notebook source
from dbenv import public_url
public_url2 = lambda *x : public_url(*x).replace('%2B','+')
fields = ['ESTADO','CLIENTE','MONTO_RECLAMADO','MONTO_RECUPERADO','source','Causa_Probable_','Cajas_','Kilos_','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_',
         'Costo_Inspeción_','Monto_Operador_','Monto_Aseguradora_','Costo_Judicial_','client_path','ACCIONES','POD','POL_clean','product','shipper_clean','operator_clean',
         'vessel_clean','client_member']
df_spark = sql('select * from prod_bronze.arm_claims_complete_cleaned').select(fields)
num_fields = [x[0] for x in df_spark.dtypes if x[1] == 'double']
num_fields.remove('Cajas_')
num_fields.remove('Kilos_')
filters = [col(x).isNotNull() for x in num_fields]
logical_or = lambda u, v : (u) | (v)
df_spark_2 = df_spark.filter(reduce(logical_or, filters))

df = df_spark.toPandas()
dfalt = df.fillna(0)

default_fields = fields
def get_a_dataset(fields:list, start_df, member, *filters) : 
    """
    fields - list of fields that you want
    start_df in [df, dfalt] (dfalt has filled na values with 0)
    member ucc or all (None)
    filters - list of filters you want to apply to dataset (like status, field is not null, etc.)
    """
    assert member in ['ucc','all','tercero'] or member is None, 'invalid member'
    if member == 'ucc' : 
        member_filter = (start_df['client_member'] != 'Tercero')
    elif member == 'all' or member is None : 
        member_filter = (np.zeros_like(start_df['client_member'])==0)
    elif member == 'tercero' : 
        member_filter = (start_df['client_member'] == 'Tercero')
    else : 
        raise ValueError('???')
    logical_and = lambda u, v : (u) & (v)
    if len(filters) > 0 : 
        other_filters = reduce(logical_and, filters)
    else : 
        other_filters = (np.zeros_like(start_df['client_member'])==0)
    df = start_df.copy()[(member_filter) & (other_filters)][fields]
    return df
    
    
def predict_severity(df, product, deductible, limit) : 
    """
    
    Predict claim cost severity for a container of <product> with 
    <deductible> and <limit>
    
    df - table to reference (pandas dataframe, or potentially spark?)
    product - an applicable product (apple, blueberry, citrus,..., other)
    deductible - a number between 5000 and 250000
    limit - a number between 5000 and 250000, must be larger than deductible
    
    """
    valid_dedlim = np.arange(5000, 255000, 5000)
    assert np.float(deductible) in valid_dedlim, f"deductible not valid {deductible}"
    assert np.float(limit) in valid_dedlim and limit > deductible, f"limit not valid {limit}"
    products_available = np.unique(df['product'].values)
    assert product in products_available, f"{product} not valid, must be one of \
    {', '.join(products_available)}"
    
    
    # on to querying table
    # assume pandas
    ded_row = df[(df['product']==product)&(df['cap_value']==deductible)]
    lim_row = df[(df['product']==product)&(df['cap_value']==limit)]
    
    assert ded_row.shape[0]==1 and lim_row.shape[0]==1, "row size error"
    val_up, val_low = lim_row['Exp_X_wedge_d'].values[0], ded_row['Exp_X_wedge_d'].values[0]
    return val_up - val_low
