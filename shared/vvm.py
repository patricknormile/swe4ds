import numpy as np


def get_vvm_percent_life_lost(series, time_interval_minutes, vvm_type):
    ''' Calculates vvm percent life loss.

    Returns percent of life lost for a series of temperature readings with
    the same time interval.

        Example:
                import pandas as pd
                my_series = pd.Series([5,5,5,5,5])
                get_vvm_percent_life_lost(my_series, 10, vvm_type=2)

    Keyword arguments:
    series -- pandas.series of temperature readings in Celsius
    time_interval_minutes -- number of minutes between temperature readings
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''

    return((series.apply(lambda t: get_vvm_one_point(t, time_interval_minutes, vvm_type))).sum())


def get_vvm_percent_life_lost_series(series, time_interval_minutes, vvm_type):
    ''' Calculates vvm percent life loss.

    Returns series of percent of life lost at each reading for a series of temperature readings with
    the same time interval.

    Example:
        import pandas as pd
        my_series = pd.Series([5,5,5,5,5])
        get_vvm_percent_life_lost_series(my_series, 10, vvm_type=2)

    Keyword arguments:
    series -- pandas.series of temperature readings in Celsius
    time_interval_minutes -- number of minutes between temperature readings
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''

    return((series.apply(lambda t: get_vvm_one_point(t, time_interval_minutes, vvm_type))).cumsum())


def get_vvm_one_point(temperature, time_interval_minutes, vvm_type):
    '''Helper function calculating vvm life lost for one temperature and time.

    Returns percent of life lost for a single temperature reading and time interval.

    Example:
        get_vvm_one_point(3.5, 225*24*60, vvm_type=2)

    Keyword arguments:
    temperature -- A temperature readings in Celsius (float)
    time_interval_minutes -- number of minutes the temperature was held
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''
    if vvm_type == 2:
        A = 1.4422e17
        E = 12429
    elif vvm_type == 7:
        A = 2.1532e18
        E = 13652
    elif vvm_type == 14:
        A = 1.0766e18
        E = 13652
    elif vvm_type == 30:
        A = 5.1131e17
        E = 13657

    days = time_interval_minutes/(60*24)
    return(A*np.exp(-E/(temperature+273.15))*days*100)
