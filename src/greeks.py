import numpy as np
from scipy.stats import norm

def black76_greeks(F, K, T, sigma, cp, df=1.0):
    """Greeks of a Black-76 option. Units:
    delta per 1 point move in the forward, gamma per point^2,
    vega per 1 volatility point (1%), theta per calendar day."""
    sqT = np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * sigma**2 * T) / (sigma * sqT)
    pdf = norm.pdf(d1)
    delta = df * norm.cdf(d1) if cp == "C" else -df * norm.cdf(-d1)
    gamma = df * pdf / (F * sigma * sqT)
    vega = df * F * pdf * sqT / 100
    theta = -df * F * pdf * sigma / (2 * sqT) / 365
    return dict(delta=delta, gamma=gamma, vega=vega, theta=theta)