# Databricks notebook source
from functools import reduce
from pyspark.sql import DataFrame
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType, FloatType
from pyspark.sql.functions import lit, col, udf
from pyspark.sql import functions as f
from pyspark.sql.window import Window

def check_aggdict(aggdict) : 
    """
    check if aggdict has right shape
    doesn't check if types are correct
    """
    
    n = len(aggdict)
    logic_array = np.array([False] * n)
    for i, k in enumerate(aggdict) :
        test = False
        v = aggdict[k]
        if len(v) == 2 : 
            test = True
        logic_array[i] = test
        
    return logic_array.all()

def weighted_median_df(df, groupby, weightfield, statfield) : 
    """
    creates a dataframe that has the weighted median of statfield for each
    key in groupby, weighted by weightfield
    output can be joined back to original dataframe or grouped/agged
    dataframe grouped by same groupby
    
    creates cumulative distribution, finds first instance of cumulative distribution
    where at least half of pallets are below the mark
    
    df - pyspark dataframe
    groupby - column name, column, or list of columns (ex 'product', ['product','customer'])
    weightfield - string for weight field name (ex 'quantity')
    statfield - string for weight of field you wish to calculate median
    """
    if isinstance(groupby, list) : 
        select_fields = groupby + [statfield]
    else : 
        select_fields = [groupby, statfield]
    w0 = Window().partitionBy(groupby)
    w1 = Window().partitionBy(groupby).orderBy(statfield)
    df_new = (df
              .withColumn('cumulative_sum', f.sum(weightfield).over(w1))
              .withColumn('total_sum', f.sum(weightfield).over(w0))
              .withColumn('percent_of_total', 
                          (
                              col('cumulative_sum').cast(FloatType()) 
                              / 
                              col('total_sum').cast(FloatType()))
                         )
              .withColumn('breaks_50',
                          f.when(f.max('percent_of_total').over(w1) > 0.5,
                                lit(1))
                          .otherwise(lit(0))
                         )
              .filter(col('breaks_50')==lit(1))
              .withColumn('rn', f.row_number().over(w1))
              .filter(col('rn')==lit(1))
              .select(select_fields)
              .withColumnRenamed(statfield, 'weighted_median_' + statfield)
             )
    return df_new

def df_agg_weighted_median(df, aggdict: dict, groupby) : 
    """
    aggregate a dataframe over the groupby fields
    aggdict is a dictionary with two keys : 
        'normal' : whose value is a dictonary with structure
            {'field_alias':[aggfunciton, 'column_name']}
        and
        'weighted' : whose value is a dictionary with this structure
            {'field_alias':[['weight_field',...], ['stat_field',...]]}
            (it will use weighted_median_df on each weight_field,stat_field combination)
    The results will be combined on the groupby key into a single df
    """
    assert len(aggdict.keys())==2
    normal_aggdict = aggdict['normal']
    weighted_aggdict = aggdict['weighted']
    weight_fields = weighted_aggdict[0]
    stat_fields = weighted_aggdict[1]
    assert isinstance(weight_fields, list)
    assert isinstance(stat_fields, list)
    assert check_aggdict(normal_aggdict)
    
    df_l = (df
            .groupBy(groupby)
            .agg(
                *(v[0](v[1]).alias(k) for k,v in normal_aggdict.items())
            )
           )
    df_rs = [weighted_median_df(df, groupby, w, s) for w,s in zip(weight_fields, stat_fields)]
    df_r = reduce(lambda x, y : x.join(y, groupby, 'inner'), df_rs)
    df_out = df_l.join(df_r, groupby, 'inner')
    return df_out
