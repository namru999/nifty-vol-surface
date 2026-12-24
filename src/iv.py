import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

def black76(F, K, T, sigma, cp, df=1.0):
    """Black-76 price of a European option on forward F, discounted by df."""
    d1 = (np.log(F / K) + 0.5 * sigma**2 * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    if cp == "C":
        return df * (F * norm.cdf(d1) - K * norm.cdf(d2))
    return df * (K * norm.cdf(-d2) - F * norm.cdf(-d1))

def implied_vol(price, F, K, T, cp, df=1.0):
    """Volatility at which Black-76 matches the market price (NaN if none exists)."""
    intrinsic = df * (max(F - K, 0) if cp == "C" else max(K - F, 0))
    if price <= intrinsic:
        return np.nan
    try:
        return brentq(lambda s: black76(F, K, T, s, cp, df) - price, 1e-4, 5.0)
    except ValueError:
        return np.nan

def fit_forward(c, T, r=0.06, n_strikes=6):
    """Forward from put-call parity, C - P = df*(F - K), using the strikes nearest the money.
    df comes from an assumed interest rate r; the median over several strikes resists stale prices."""
    df = np.exp(-r * T)
    both = c.pivot_table(index="strike", columns="type", values="price").dropna()
    if len(both) < 3:
        return np.nan, df
    both = both.iloc[(both["C"] - both["P"]).abs().argsort()[:n_strikes]]   # nearest the money
    F = np.median(both.index + (both["C"] - both["P"]) / df)
    return F, df