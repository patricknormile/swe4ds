# Databricks notebook source
import re
import pandas as pd
import numpy as np

def get_words_from_ws(big_string) : 
    """
    used below to get single or 2 pair words/dates from string with a lot of whitespace
    """
    regex = "(\S+\s{1}\S+\s\S+\s\S+)|(\S+\s{1}\S+\s\S+)|(\S+\s{1}\S+)|(\S+)"
    match = [x.group() for x in re.finditer(regex, big_string)]
    return match

def population_loop(data_without_headers) : 
    """
    pass through data until all rows are labeled with good, mode, origin
    use below
    """
    data = data_without_headers
    out_data = []
    base = data[0]
    if re.match('\S+\s+',base) is not None :
        base_good = re.sub('\s','',base)
        cur_good = re.sub('\s','',base)
    else : 
        raise ValueError(f"First row doesn't have correct format \S+\s+ {base}")
    cur_mode,cur_orig = '',''
    for i, val in enumerate(data[1:], 1) : 
        if re.match('\S+\s+',val) is not None : 
            #new good type
            cur_good = re.sub('\s','',val)
            cur_mode = ''
            cur_orig = ''
            sub_data = get_words_from_ws(val) 
            if len(sub_data) > 1 : 
                if len(sub_data) < 5 : #is actually just a long name with many blank spaces
                    cur_good = ' '.join(sub_data)
                else : 
                    cur_good = base_good + ' ' + sub_data[0]
                    out_data.append((cur_good,cur_mode,cur_orig,*sub_data))
        elif re.match('\s{2}\S+\s+',val) is not None : 
            # new mode of transportation
            cur_mode = re.sub('\s','',val)
            cur_orig = ''
            sub_data = get_words_from_ws(val)
            if len(sub_data) > 1 : 
                cur_mode = sub_data[0]
                out_data.append((cur_good,cur_mode,cur_orig,*sub_data))
        elif re.match('\s{4}\S+\s+.+',val) is not None : 
            sub_data = get_words_from_ws(val)
            cur_orig = sub_data[0]
            out_data.append((cur_good,cur_mode,cur_orig,*sub_data))
        else : 
            raise ValueError('case not accounted for')
    return out_data

def parse_text_data(data) : 
    """
    read data from link on 'https://www.ams.usda.gov/market-news/fruit-and-vegetable-weekly-us-commodity-shipment-reports-commodity'
    data saved on .txt file as bytes
    parse to string
    get rid of meaningless rows
    find column headers
    extract data from lower rows
    """
    # parse to string
    str_data = bytes.decode(data).split('\r\n')
    
    #remove meaningless rows
    str_data_pop = [x for x in str_data if x != ' '*len(x)]
    first_line_text = re.sub('\s','',str_data_pop[0])
    second_line_text = str_data_pop[1]
    file_date = re.search('\w{3} \d{2} \d{4}',second_line_text).group()
    post_header = 0
    while True : 
        if re.search('[(]AMOU',str_data_pop[post_header]) is None : 
            post_header += 1
        else : 
            post_header += 1
            break
    equal_row = post_header 
    while True : 
        if equal_row < len(str_data_pop) : 
            if re.sub('\s','',str_data_pop[equal_row]) == first_line_text : 
                break
            else : 
                equal_row += 1
        else : 
            break
    units = re.sub('(\s+[(])|([)]\s+)','',str_data_pop[post_header-1])
    current_data = str_data_pop[post_header:equal_row]
    
    # find column headers
    header_words_extract = [get_words_from_ws(x)[1:] for x in current_data[:3]]
    longest_list = max(map(len,header_words_extract))
    header_words_all = (x + ['']*(longest_list - len(x)) if len(x) < longest_list else x 
                        for x in header_words_extract)
    header_words_join = [' '.join([x,y,z]) for x,y,z in zip(*header_words_all)]
    
    commodity_label = re.sub("\s+.+",'',current_data[0])
    mode_label = re.sub('\s{2}|\s+.+','',current_data[1])
    origin_label = re.sub('\s{5,}.+|\s{4}','',current_data[2])
    
    # parse the data
    parse_data = population_loop(current_data[3:])
    
    data_list = []
    for item in parse_data : 
        assert len(item) == 4 + len(header_words_join), f"""{item} does not have right lenght. should be {4+len(header_words_join)} but it is {len(item)}"""
        data_list += [[*item[:4]]+[h,item[i],units,file_date] for i,h in enumerate(header_words_join,4)]
    columns = [commodity_label,mode_label,origin_label,'origin_alt','time_period','value','units','file_date']
    return pd.DataFrame(data_list,columns=columns)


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
    outdf = tdf[['COMMODITY','MODE','ORIGIN','range_type','start_time','end_time','units','units_value','value','file_date','link_name','time','__ingested_at']]
    cols = outdf.columns
    outdf.columns = [x.lower() for x in cols]
    return outdf

