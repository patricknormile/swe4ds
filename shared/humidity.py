import math


def rH_to_sH(rh, C):
    '''
    Calculates approximate specific humidity from relative humidity and temperature
    in Celsius. The approximation is due to the need to approximate pressure.

    Returns absolute humidity in kg/m3.

    Keyword arguments:
    rh - relative humidity percent
    C - temperature in Celsius
    '''
    sh = (rh/100) * 2.541*(10**6)*math.exp(-5415/(C+273.15))*(18/29)
    return(sh)


def rH_to_aH(rh, C):
    '''
    Calculates approximate absolute humidity from relative humidity and temperature
    in Celsius. The approximation is due to the need to approximate pressure.

    Returns Absolute humidity in grams/m3 accurate to within 0.1% in temperature range
    -30, +35C.

    Keyword arguments:
    rh - relative humidity percent
    C - temperature in Celsius
    '''
    ah = (6.112*math.exp((17.67*C)/(C+243.5))*rh*2.1674) / (273.15 + C)
    return(ah)
