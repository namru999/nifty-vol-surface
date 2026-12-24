import numpy as np
from scipy.optimize import least_squares

def svi_w(k, a, b, rho, m, sigma):
    """Raw SVI: total implied variance w = iv^2 * T as a function of log-moneyness k."""
    return a + b * (rho * (k - m) + np.sqrt((k - m) ** 2 + sigma ** 2))

def fit_svi(k, w, T):
    """Least-squares fit of the 5 SVI parameters to one expiry's (k, w) points."""
    k, w = np.asarray(k), np.asarray(w)
    x0 = [w.min(), 0.1, -0.5, 0.0, 0.1]                       # starting guess
    lo = [-1.0, 0.0, -0.999, -0.5, 1e-4]                      # b >= 0, |rho| < 1, sigma > 0
    hi = [ 1.0, 5.0,  0.999,  0.5, 1.0]
    res = least_squares(lambda p: svi_w(k, *p) - w, x0, bounds=(lo, hi))
    a, b, rho, m, sigma = res.x
    min_w = a + b * sigma * np.sqrt(1 - rho ** 2)             # lowest total variance on the curve
    return dict(a=a, b=b, rho=rho, m=m, sigma=sigma,
                rmse_vol=np.sqrt(np.mean((np.sqrt(np.maximum(svi_w(k, *res.x), 0) / T) - np.sqrt(w / T)) ** 2)),
                min_w_ok=min_w >= 0)

def fit_svi_noarb(k, w, T, prev=None, grid=np.linspace(-0.3, 0.3, 121),
                  cal_grid=np.linspace(-0.12, 0.10, 45), penalty=100.0):
    """SVI fit with arbitrage penalties:
    - butterfly: g(k) >= 0 on a wide grid (no negative probability density)
    - calendar: w(k) >= prev expiry's w(k) where we have prices (cal_grid), if prev is given
    - m kept inside the range of the data, so the smile's bottom sits where we have prices."""
    from src.arb import butterfly_g
    k, w = np.asarray(k), np.asarray(w)
    w_prev = None if prev is None else svi_w(cal_grid, prev["a"], prev["b"], prev["rho"], prev["m"], prev["sigma"])

    def resid(p):
        a, b, rho, m, sigma = p
        fit_err = (svi_w(k, *p) - w) / w.mean()                       # scaled so all terms are comparable
        g = butterfly_g(grid, dict(a=a, b=b, rho=rho, m=m, sigma=sigma))
        bfly = penalty * np.minimum(g, 0) / len(grid) ** 0.5           # only negative g is punished
        cal = np.zeros(0) if w_prev is None else \
            penalty * np.minimum(svi_w(cal_grid, *p) - w_prev, 0) / w.mean() / len(cal_grid) ** 0.5
        return np.concatenate([fit_err / len(k) ** 0.5, bfly, cal])

    x0 = [w.min() * 0.5, 0.1, -0.3, 0.0, 0.1]
    lo = [-1.0, 0.0, -0.999, k.min(), 1e-3]
    hi = [ 1.0, 5.0,  0.999, k.max(), 1.0]
    res = least_squares(resid, x0, bounds=(lo, hi))
    a, b, rho, m, sigma = res.x
    return dict(a=a, b=b, rho=rho, m=m, sigma=sigma,
                rmse_vol=np.sqrt(np.mean((np.sqrt(np.maximum(svi_w(k, *res.x), 0) / T) - np.sqrt(w / T)) ** 2)),
                min_w_ok=a + b * sigma * np.sqrt(1 - rho ** 2) >= 0)