import numpy as np


def get_mkt(H, temps, R=0.008314472):
    '''
    Calculates mean kinetic temperature. See
    https://en.wikipedia.org/wiki/Mean_kinetic_temperature

    Returns mean kinetic temperature in Celsius

    Keyword Arguments
    H --  float. activation energy. 83.14472 for vaccines.
    temps -- array of temperature values in Celsius
    '''
    temps_k = [t+273.15 for t in temps]
    numer = -H/R
    summand = [np.exp(-H/(R*T)) for T in temps_k]
    avg_summand = np.mean(summand)
    denom = np.log(avg_summand)
    result_k = numer/denom
    result_c = result_k - 273.15
    return(result_c)
