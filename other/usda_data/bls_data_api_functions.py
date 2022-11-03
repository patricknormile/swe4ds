# Databricks notebook source
import requests
import json
from io import StringIO

parsyl_bls_api_key = dbutils.secrets.get(scope="data-science", key="bls-api-key")

def make_series(*args) : 
    """
    create api series id by joining all strings together
    for example, producer prices, non-adjusted for seasonality,
    farm products, grapefruits would take inputs
    'WP','U','01','110101'
    and return 'WPU01110101'
    """
    return ''.join(args)

def _api_series_query_(series:list,start_year,end_year) : 
    """
    query usda api
    """
    ID = series
    assert len(ID) <= 50, "too many in series"
    headers = {'Content-type': 'application/json'}
    data = json.dumps(
        {
            "seriesid": ID,
            "startyear":repr(start_year), 
            "endyear":repr(end_year),
            "registrationkey":parsyl_bls_api_key
        }
    )
    p = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data, headers=headers)
    json_data = json.loads(p.text)
    out_series = json_data['Results']['series']
    outdata = []
    for s in out_series : 
        outid = s['seriesID']
        data = pd.DataFrame(s['data'])
        data['series_id'] = outid
        outdata.append(data)
    return pd.concat(outdata, axis=0)

def api_series_query(series, start_year, end_year) : 
    """
    wrapper for function in case length of series is too long
    """
    if isinstance(series, str) : 
        return _api_series_query_([series],start_year,end_year)
    elif isinstance(series, list) and len(series) <= 50 : 
        return _api_series_query_(series,start_year,end_year)
    else : 
        n = len(series)
        id_bands = np.concatenate((np.arange(0,n,50),np.array([n])))
        id_blocks = [id_bands[i:i+2] for i in range(len(id_bands)-1)]
        out = []
        for i,j in id_blocks : 
            new_series = series[i:j]
            df = _api_series_query_(new_series,start_year,end_year)
            out.append(df)
        return pd.concat(out, axis=0)
        

def make_table(url) : 
    """
    doc
    """
    data_str = bytes.decode(requests.get(url).content)
    buf = StringIO(data_str)
    df = pd.read_csv(buf, sep='\t')
    return df
def make_groupitem_tables() : 
    """
    get contents form bls page for group/item lookup
    """
    groupcode_url = "https://download.bls.gov/pub/time.series/wp/wp.group"
    itemcode_url = "https://download.bls.gov/pub/time.series/wp/wp.item"
    groupdf = make_table(groupcode_url)
    itemdf = make_table(itemcode_url)
    return groupdf, itemdf
