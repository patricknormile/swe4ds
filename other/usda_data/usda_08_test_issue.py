# Databricks notebook source
# MAGIC %md
# MAGIC ## DO NOT RUN THIS
# MAGIC 
# MAGIC this was used just to find the error that crashed this script in early Jan. 2023
# MAGIC 
# MAGIC The issue was in the `get_words_from_ws` function, it returned an extra list element when there were more than 4 words in a column. 
# MAGIC 
# MAGIC For example, `COMMODITY TOTAL (OLD SEASON)       1822     1822     2102        64472        61192       109184` returned as `['COMMODITY TOTAL (OLD' ,'SEASON)', '1822','1822','2102', '64472','61192','109184']` rather than the expected `['COMMODITY TOTAL (OLD SEASON)', '1822','1822','2102', '64472','61192','109184']`

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

# MAGIC %run "./usda_data_commodity_report_functions"

# COMMAND ----------

from dbenv import db_name # use this
from datetime import datetime
site='https://www.ams.usda.gov/market-news/fruit-and-vegetable-weekly-us-commodity-shipment-reports-commodity'
site_content = requests.get(site).content
soup = bs(site_content)
table_links = soup.find_all('td')
links_names = [(y.get('href'),[*y.children][0]) for x in table_links for y in x.find_all('a')]
track={}
for l,n in links_names : 
    url = urljoin(site,l)
    track[n] = requests.get(url).content
now = time.ctime()
now_time = datetime.strptime(now, "%a %b %d %H:%M:%S %Y")
data_collected = []
for k,v in track.items() : 
    try : 
        data_ = parse_text_data(v)
    except : 
        raise ValueError(k)
    data_['link_name'] = k
    data_['time'] = now
    data_['__ingested_at'] = now_time
    data_collected.append(data_)

# COMMAND ----------

parse_text_data(track['Potatoes, Chip'])

# COMMAND ----------

data = track['Potatoes, Chip']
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
for j,item in enumerate(parse_data) : 
    assert len(item) == 4 + len(header_words_join), f"""{item} does not have right lenght. should be {4+len(header_words_join)} but it is {len(item)}, space {j}"""
    data_list += [[*item[:4]]+[h,item[i],units,file_date] for i,h in enumerate(header_words_join,4)]
columns = [commodity_label,mode_label,origin_label,'origin_alt','time_period','value','units','file_date']

# COMMAND ----------

header_words_extract

# COMMAND ----------

[*map(len,population_loop([current_data[3],current_data[4],current_data[5],current_data[3],current_data[-2],current_data[-1]]))]

# COMMAND ----------

get_words_from_ws("COMMODITY TOTAL (OLD SEASON)       1822     1822     2102        64472        61192       109184")

# COMMAND ----------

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

# COMMAND ----------


