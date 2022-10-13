# Databricks notebook source
import re
import pandas as pd
import numpy as np

def get_words_from_ws(big_string) : 
    """
    used below to get single or 2 pair words/dates from string with a lot of whitespace
    """
    regex = "(\S+\s{1}\S+\s\S+)|(\S+\s{1}\S+)|(\S+)"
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
###### need to parse out dates from time_period column
