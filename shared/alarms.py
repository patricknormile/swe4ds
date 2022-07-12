import numpy as np
import pandas as pd


def create_freeze_events(series, time_in_tens):
    '''
    Creates series indicating beginning of freeze alarms.

    Returns binary series (1 indicating beginning of freeze alarm, else 0) of same length of input series

    kwargs:
    series -- pandas.series of temperature readings in Celsius at ten minute time intervals
    time_in_tens -- number of ten minute readings to cause excursion,
    temp_threshold -- temperature threshold to trigger excursion
    '''

    freeze_event_series = np.where(
        (series.rolling(min_periods=1, window=time_in_tens).sum() == time_in_tens), 1, 0)

    freeze_event_series = np.where((pd.Series(freeze_event_series) == 1) & (pd.Series(freeze_event_series).shift(1) == 1),
                                   0, pd.Series(freeze_event_series))

    return freeze_event_series


def create_heat_alarms(series, time_in_tens):
    '''
    Creates series indicating beginning of freeze alarms.

    Returns binary series (1 indicating beginning of freeze alarm, else 0) of same length of input series

    kwargs:
    series -- pandas.series of temperature readings in Celsius at ten minute time intervals
    time_in_tens -- number of ten minute readings to cause excursion,
    temp_threshold -- temperature threshold to trigger excursion
    '''

    heat_alarm_series = np.where(
        (series.rolling(min_periods=1, window=time_in_tens).sum() == time_in_tens), 1, 0)

    heat_alarm_series = np.where((pd.Series(heat_alarm_series) == 1) & (
        pd.Series(heat_alarm_series).shift(1) == 1), 0, pd.Series(heat_alarm_series))

    return heat_alarm_series
