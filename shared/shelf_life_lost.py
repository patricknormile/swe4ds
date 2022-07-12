import pandas as pd
'''
Most relevant function here is apply_SLL_formula. here's an example of how it works:
SLL = temps_and_ship.groupby(['shipment_id', 'device_id']).temperature.apply(apply_SLL_formula)\
    .reset_index().rename(columns = {'temperature': 'SLL'})
SLL

temps_and_ship is a dataframe that has temperature readings (not excursions) for a group of shipments
with their associated device ids. it returns a dataframe with the shelf life lost for each shipment
as recorded by each device. there may be more than one row returned for each shipment if the shipment
has more than one device associated with it, and those devices may record somewhat different shelf lives lost.

'''


def apply_SLL_formula(ser, time_interval=10):  # time_interval should be in minutes
    return(ser.apply(lambda x: ((1+(.1*x))**2)*(time_interval/(60*24))).sum())


def convert_to_trapezoidal(ser):
    trapezoidal = (ser.shift(1) + ser) / 2
    return(trapezoidal)


def get_shelf_life_lost(ser):
    ser = convert_to_trapezoidal(ser)
    SLL = apply_SLL_formula(ser)
    return(SLL)
