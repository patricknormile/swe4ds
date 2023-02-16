# Databricks notebook source
# MAGIC %md
# MAGIC # Time Temperature Equivalence
# MAGIC 
# MAGIC This notebook has a time temeprature equivalence function for wine.
# MAGIC 
# MAGIC Based on <a href="https://www.sciencedirect.com/science/article/pii/S2214289421000740?via%3Dihub">this white paper</a>, section 3.3

# COMMAND ----------

import numpy as np
def time_temperature_equivalence_single(
    T_1 = 15., 
    T_2 = 15.,
    Q_10 = 2.,
    time_elapse = 1.
) : 
    """
    Calculate Time-Temperature Equivalence based on steps in 
    https://www.sciencedirect.com/science/article/pii/S2214289421000740?via%3Dihub 
    section 3.3
    
    Derived from formula \\( Q_{10} = \(\frac{R_2}{R_1}\)^{\frac{10}{\(T_2 - T_1\)}}\\)
    
    T_1 : Reference temperature (for the whitepaper, it is 15ºC).
    T_2 : Temperature recorded by the data logger at different time points.
    Q_10 : the temperature coefficient - rate of change of a reaction for 10ºC rise 
            in temperature. In the whitepaper it is 2.
    time_elapse : the duration over which the temperature (T_2) is different from 
            the reference temperature (T_1). In hours.
    """
    if T_2 != T_1 : 
        out = time_elapse *  Q_10 ** ( ( T_2 - T_1 ) / 10. ) 
    else :
        out = 0.
    return out

def time_temperature_equivalence(
    series = None,
    times = None,
    T_1 = 15.,
    Q_10 = 2.,
) : 
    """
    Calculate Time-Temperature Equivalence for a series of TTR readings
    
    series : A series of temperature readings in degrees Celcius
    times : a series with time durations in hours
    """
    assert len(series) == len(times), "Series length mismatch"
    series = np.array(series)
    times = np.array(times)
    ptte = lambda x, y : time_temperature_equivalence_single(T_1=T_1, 
                                                             T_2=x, 
                                                             Q_10=Q_10, 
                                                             time_elapse=y
                                                            )
    tte = np.vectorize(ptte)
    return tte(series, times).sum()

# COMMAND ----------

# MAGIC %md
# MAGIC # Compare to whitepaper
# MAGIC 
# MAGIC Try to match scenarios as close as possible

# COMMAND ----------

import matplotlib.pyplot as plt

n_1, n_2, n_3 = 31, 25, 42*24+1
t_1, t_2, t_3 = np.arange(n_1), np.arange(n_2), np.arange(n_3) / 24.
dur_1, dur_2, dur_3 = np.ones(n_1), np.ones(n_2), np.ones(n_3)
S1_0 = np.array([15.] * n_1)
S1_1 = np.array([30. if (i >= 1) and (i <= 10) else 15. for i in range(n_1)])
S1_2 = np.array([30. if (i >= 1) and (i <= 20) else 15. for i in range(n_1)])
S1_3 = np.array([30. if (i >= 1) else 15. for i in range(n_1)])
S1_4 = np.array([40. if (i >= 1) and (i <= 10) else 15. for i in range(n_1)])
S1_5 = np.array([40. if (i >= 1) and (i <= 20) else 15. for i in range(n_1)])
S1_6 = np.array([40. if (i >= 1) else 15. for i in range(n_1)])

S2_0 = np.array([15.] * n_2)
S2_1 = np.array([30. if (i >= 1) else 15. for i in range(n_2)]) + np.array([5. if (i >= 13) else 0. for i in range(n_2)])
S2_2 = np.array([35. if (i >= 1) else 15. for i in range(n_2)]) + np.array([5. if (i >= 13) else 0. for i in range(n_2)])

S3_0 = np.array([15.] * n_3)
S3_1 = S3_0 + np.concatenate((np.linspace(0, 25, 15 * 24), np.zeros(n_3 - 15 * 24)))
S3_2 = S3_0 + np.concatenate((np.linspace(0, 25, 30 * 24), np.zeros(n_3 - 30 * 24)))
S3_3 = S3_0 + np.linspace(0, 25, n_3)
S3_4 = S3_0 + np.concatenate((np.linspace(0, 25, 15 * 24), 25*np.ones(n_3 - 15 * 24)))
S3_5 = S3_0 + np.concatenate((np.linspace(0, 25, 30 * 24), 25*np.ones(n_3 - 30 * 24)))

fig, ax = plt.subplots(nrows=6, ncols=3, figsize=(20,15))
def subplot(i,j,t,s) : 
    ax[i,j].plot(t,s, marker='o')
    ax[i,j].set_ylim((0,50))
subplot(0,0,t_1,S1_0)
subplot(0,1,t_1,S1_1)
subplot(0,2,t_1,S1_2)
subplot(1,0,t_1,S1_3)
subplot(1,1,t_1,S1_4)
subplot(1,2,t_1,S1_5)
subplot(2,0,t_1,S1_6)
subplot(3,0,t_2,S2_0)
subplot(3,1,t_2,S2_1)
subplot(3,2,t_2,S2_2)
subplot(4,0,t_3,S3_0)
subplot(4,1,t_3,S3_1)
subplot(4,2,t_3,S3_2)
subplot(5,0,t_3,S3_3)
subplot(5,1,t_3,S3_4)
subplot(5,2,t_3,S3_5)
plt.show()

# COMMAND ----------

series = [S1_0,S1_1,S1_2,S1_3,S1_4,S1_5,S1_6,S2_0,S2_1,S2_2,S3_0,S3_1,S3_2,S3_3,S3_4,S3_5]
names = ['S1_0','S1_1','S1_2','S1_3','S1_4','S1_5','S1_6','S2_0','S2_1','S2_2','S3_0','S3_1','S3_2','S3_3','S3_4','S3_5']
durs = [dur_1]*7 + [dur_2]*3 + [dur_3]*6
q10, T1 = 2., 15.

def printout(d,n,s) : 
    value_days = time_temperature_equivalence(series=s,times=d,T_1=T1,Q_10=q10)/24.
    return f"{n} tte to reference in days : {round(value_days ,1)}"
for d,n,s in zip(durs, names, series) : 
    print(printout(d,n,s))
