# Databricks notebook source
from functools import reduce
from pyspark.sql import DataFrame
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType, FloatType
from pyspark.sql.functions import lit, col, udf
from pyspark.sql import functions as f
from pyspark.sql.window import Window


def fudf(val):
    """
    concatenate repeated
    to be used in spark array type to union arrays in .groupBy
    """
    return reduce(lambda x, y : x + y, val)

flattenUdf = udf(fudf, ArrayType(IntegerType()))

def median_array(stat, quantity) : 
    """
    Combine all arrays in group and sort
    First step - repeat array quantity * [value]
    Next - collect all repeated arrays in group
    Next - flatten arrays to single array
    Next - sort lowest to highest
    Ex. if group has [3,4,5], [2,1], [3,5,7]
    the result would be [1,2,3,3,4,5,5,7]
    Assumes inputs are integers
    """
    return f.array_sort(flattenUdf(f.collect_list(f.array_repeat(stat,col(quantity).cast(IntegerType())))))

def median(array) : 
    """
    Calculate median as either average of two values straddling mid point
    or mid point
    needs pre-sorted array as input
    """
    array = [*map(float,array)]
    size = len(array)
    if size % 2 == 0 : 
        return (array[int(size/2)] + array[int(size/2)-1])/2
    else : 
        return array[int(size/2)]
    
median_spark = udf(median, FloatType())

if __name__ == '__main__' : 
    print("""
DON'T USE THIS IT IS SO BAD! IT WILL CRASH THE CLUSTER IF USED ON A BIG DATASET    

Using these to calculate pallet weighted median :

Use in DataFrame.agg() after grouping

For example, 

desired_df = (
    df
    .groupBy('warehouse_customer_name')
    .agg(
        f.expr('percentile(dwell_time, 0.5)').alias('unweighted_median'),
        median_spark(median_array('dwell_time','quantity')).alias('quantity_weighted_median')
    )
)
""")

# COMMAND ----------

#### want to add this in as function that can join back to other agged data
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
