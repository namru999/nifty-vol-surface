import numpy as np
from src.svi import svi_w

def svi_derivs(k, a, b, rho, m, sigma):
    """w, w' and w'' of raw SVI (first and second derivative in k)."""
    d = k - m
    r = np.sqrt(d ** 2 + sigma ** 2)
    w = a + b * (rho * d + r)
    w1 = b * (rho + d / r)
    w2 = b * sigma ** 2 / r ** 3
    return w, w1, w2

def butterfly_g(k, p):
    """Gatheral's density function g(k). g < 0 anywhere means butterfly arbitrage
    (a negative probability density for where Nifty ends up)."""
    w, w1, w2 = svi_derivs(k, p["a"], p["b"], p["rho"], p["m"], p["sigma"])
    return (1 - k * w1 / (2 * w)) ** 2 - (w1 ** 2 / 4) * (1 / w + 0.25) + w2 / 2

def calendar_ok(k, p_near, p_far):
    """Total variance must not fall as expiry lengthens: w_far(k) >= w_near(k) for every k."""
    wn = svi_w(k, p_near["a"], p_near["b"], p_near["rho"], p_near["m"], p_near["sigma"])
    wf = svi_w(k, p_far["a"], p_far["b"], p_far["rho"], p_far["m"], p_far["sigma"])
    return wf - wn