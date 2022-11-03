# Databricks notebook source
# MAGIC %md 
# MAGIC # Overview
# MAGIC 
# MAGIC Take outputs from usda_data_03_commodity_reports.py and usda_data_04_previous_snapshot.py and clean up the tables.
# MAGIC  - Parse time range column to dates or summary indicators
# MAGIC  - turn numeric fields to numbers or null
# MAGIC  - units
# MAGIC  - fix missing modes/origin

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

def is_date_range(value) : 
    """
    return if it is a date range (and what range) or 
    total season up to date, last season
    """
    re_daterange = "(?:\w{3}\s\d{2}\s){2}\d{4}"
    re_total_this = "TOTAL THIS SEASON THRU \w{3}\s\d{2}\s\d{4}"
    re_total_last = "TOTAL LAST SEASON THRU \w{3}\s\d{2}\s\d{4}"
    re_total_last_all = "TOTAL LAST SEASON"
    re_single_date = "\w{3}\s\d{2}\s\d{4}"
    if re.match(re_daterange, value) is not None : 
        matched = re.match(re_daterange, value).group()
        elements = matched.split(' ')
        assert len(elements) == 5, f"{elements} wrong length"
        yr = elements[-1]
        d0 = elements[0] + ' ' + elements[1] + ', ' + yr
        d1 = elements[2] + ' ' + elements[3] + ', ' + yr
        date0,date1 = datetime.strptime(d0, '%b %d, %Y'),datetime.strptime(d1, '%b %d, %Y')
        return 'week_range', date0,date1
    elif re.match(re_total_this, value) is not None or re.match(re_total_last, value) is not None: 
        matched = re.search(re_single_date, value).group()
        date1 = datetime.strptime(matched, '%b %d %Y')
        date0 = datetime(date1.year,1,1)
        if re.match(re_total_this, value) is not None : 
            return 'ytd_this_year',date0,date1
        else : 
            return 'ytd_last_year',date0,date1
    elif re.search(re_total_last_all, value) is not None : 
        return 'total_last_year',None, None
    elif re.match(re_single_date, value) is not None : 
        return datetime.strptime(value, '%b %d %Y'), None, None
    else : 
        raise ValueError(f"{value} Input value does not meet any string match criteria")
        
def df_cleanup(df) : 
    """
    clean up the table
        - parse time period
        - parse file date
        - parse units
        - numerize value
        - clean up mode
    """
    tdf = df.copy()    
    # file date
    tdf['file_date'] = tdf['file_date'].apply(is_date_range).apply(lambda x : x[0])
    
    # time period
    x = tdf['time_period'].apply(is_date_range)
    tdf['range_type'] = x.apply(lambda z : z[0])
    tdf['start_time'] = x.apply(lambda z : z[1])
    tdf['end_time'] = x.apply(lambda z : z[2])
    tdf['start_time'] = np.where(
        (tdf['start_time'].isna()) & (tdf['range_type'] == 'total_last_year'),
        tdf['file_date'].apply(lambda x : datetime(x.year - 1, 1, 1)),
        tdf['start_time']
    )
    tdf['end_time'] = np.where(
        (tdf['end_time'].isna()) & (tdf['range_type'] == 'total_last_year'),
        tdf['file_date'].apply(lambda x : datetime(x.year - 1, 12, 31)),
        tdf['end_time']
    )
    # units
    tdf['units'] = tdf['units'].apply(lambda x : re.search("\d{2},\d{3} LBS",x).group())
    tdf['units_value'] = tdf['units'].apply(lambda x : 
                                            re.sub(',','',re.sub(' LBS','',x))
                                           ).astype(np.int64)
    
    # numeric value
    tdf['value'] = tdf['value'].replace('-','0').astype(np.int64)
    
    # mode/origin
    tdf['MODE'] = np.where(
        (tdf['MODE']=='') & (tdf['ORIGIN']!=''),
        'ALL',
        tdf['MODE']
    )
    tdf['ORIGIN'] = np.where( # some work may be needed to determine which are import and domestic in the future, now you can have IMPORT as mode or ALL as mode for imports
        (tdf['ORIGIN']=='') & (tdf['MODE']!=''),
        tdf['origin_alt'],
        tdf['ORIGIN']
    )
    tdf['MODE'] = np.where(
        (tdf['MODE']=='') & (tdf['ORIGIN']==''),
        tdf['origin_alt'],
        tdf['MODE']
    )
    tdf['ORIGIN'] = np.where(
        (tdf['MODE']!='') & (tdf['ORIGIN']==''),
        tdf['origin_alt'],
        tdf['ORIGIN']
    )
    outdf = tdf[['COMMODITY','MODE','ORIGIN','range_type','start_time','end_time','units','units_value','value','file_date','link_name','time']]
    cols = outdf.columns
    outdf.columns = [x.lower() for x in cols]
    return outdf

dbutils.widgets.dropdown("redo","no",["no","yes"])
redo = dbutils.widgets.get("redo")=="yes"
if redo: 
    table_0_path = os.path.join(usda_table_path,'commodity_report_table_sep30')
    table_1_path = os.path.join(usda_table_path,'commodity_report_table_oct06')
    table_2_path = os.path.join(usda_table_path,'commodity_report_table_oct12')
    table_0 = pd.read_parquet(table_0_path)
    table_1 = pd.read_parquet(table_1_path)
    table_2 = pd.read_parquet(table_2_path)
    new_df = pd.concat([df_cleanup(x) for x in [table_0,table_1,table_2]], axis=0)
    new_df.to_parquet(os.path.join(usda_table_path,'commodity_report_pn'))
