import pandas as pd
from sklearn.cluster import AgglomerativeClustering

def cluster_light_events(light_event_df, num_minutes_to_cluster):
    '''Clusters light events by temporal proximity of start times.

    Uses sklearn.cluster.AgglomerativeClustering to cluster light events if
    their start times are within num_minutes_to_cluster of one another.

    Example
        light_event_df = pd.DataFrame({ 'start':[1573021683000, 1573024976000, 1573025278000, 1573272673000, 1573273626000]
                                      , 'stop' :[1573022509000, 1573025143000, 1573025721000, 1573272680000, 1573273777000]
                                      , 'lumens':[52.06, 1005.76, 693.76, 13.77, 15.66]
                                      })
        clustered = cluster_light_events(light_event_df=light_event_df, num_minutes_to_cluster=6)

    Keyword arguments:
    light_event_df -- pandas.DataFrame of light events with columns ['start', 'stop', 'lumens']
    num_minutes_to_cluster -- minimum number of minutes between start times to cluster
    '''
    X = light_event_df[['start']]
    ac = AgglomerativeClustering(
        distance_threshold=1000*60*num_minutes_to_cluster, n_clusters=None)
    ac.fit(X)
    light_event_df['light_cluster'] = ac.labels_
    cluster_starts = light_event_df.groupby(
        'light_cluster', as_index=False).start.agg({'start': 'min'})
    cluster_stops = light_event_df.groupby(
        'light_cluster', as_index=False).stop.agg({'stop': 'max'})
    cluster_lumens = light_event_df.groupby(
        'light_cluster', as_index=False).lumens.agg({'lumens': 'max'})
    light_cluster_df = pd.merge(
        cluster_starts, cluster_stops, on='light_cluster', how='outer')
    light_cluster_df = pd.merge(light_cluster_df, cluster_lumens)
    return(light_cluster_df)


def analyze_light_event(ts_data, light_start, light_stop, hrs_window, dashed_start=False):
    '''Visualizes time series and light event and calculates time and temp deltas.

    Plots the time series data associated with a light event, either with a dashed
    line for the light event start, or red & black dots for the start and stop.
    Plots the time series during [light_start - hrs_window, light_stop + hrs_window]
    where hrs_window is a configurable number of hours. Returns a dictionary containing
    the time difference in minutes and the temperature difference. Importantly the time
    difference is calculated on the time series, using the nearest records to the light
    start and stop.

    Example
        light_stop  = 1572845586000
        light_start = 1572845466000
        hrs_window = 3
        ts_data = pd.read_pickle('example_data/event_window_ts.p')
        analyze_light_event(ts_data=ts_data, light_start=light_start, light_stop=light_stop, hrs_window=hrs_window)

    Keyword arguments:
    ts_data -- pandas.DataFrame consisting of columns ['time', 'temperature', 'local_dtime']
    light_start -- epoch ms time of light event start
    light_stop -- epoch ms time of light event stop
    hrs_window -- number of hours to include in visualization on either side of light_start and stop
    dashed_start -- boolean controlling type of plot produced
    '''
    ms_window = hrs_window * 60 * 60 * 1000
    event_window_ts = ts_data[(
        ts_data.time > light_start - ms_window) & (ts_data.time < light_stop + ms_window)]
    start_row = event_window_ts.iloc[(
        event_window_ts['time']-light_start).abs().argsort()[:1]]
    start_temp = start_row.temperature.item()
    ts_start_time = start_row.local_dtime.iloc[0]

    stop_row = event_window_ts.iloc[(
        event_window_ts['time']-light_stop).abs().argsort()[:1]]
    stop_temp = stop_row.temperature.item()
    ts_stop_time = stop_row.local_dtime.iloc[0]

    # if the closest time for start/stop was the same, then make them different
    if ts_start_time == ts_stop_time:
        stop_row = event_window_ts.iloc[(
            event_window_ts['time']-light_stop).abs().argsort()[1:2]]
        stop_temp = stop_row.temperature.item()
        ts_stop_time = stop_row.local_dtime.iloc[0]

    time_diff_min = (ts_stop_time - ts_start_time).total_seconds()/60
    temp_diff = stop_temp - start_temp

    ### plot ###
    plt.plot('local_dtime', 'temperature',
             data=event_window_ts.sort_values('local_dtime'))
    if not dashed_start:
        plt.scatter(x=[ts_start_time], y=[start_temp], color='red', s=25)
        plt.scatter(x=[ts_stop_time], y=[stop_temp], color='black', s=25)

    if dashed_start:
        plt.axvline(x=ts_start_time, linestyle='dotted', color='black')

    plt.xticks(rotation=90)
    plt.ylabel('Degrees Celsius')
    plt.xlabel('Date Time: MM-DD HH')
    try:
        time_diff_min = time_diff_min.round(1)
    except:
        time_diff_min = round(time_diff_min, 1)
    plt.show()
    return({'time_diff_min': time_diff_min, 'temp_diff': temp_diff})
