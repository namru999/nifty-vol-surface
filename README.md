# Nifty Options: Implied Volatility Surface

Builds an arbitrage-free implied volatility surface for Nifty 50 index options from one day of NSE
market data (23-Dec-2026), and computes the Greeks.

## Result
- Clear **put skew**: low-strike puts trade at higher implied volatility than calls.
- The **6-day expiry** has the steepest smile: 10% at the money, rising to 30% at 10% below the forward.
- **Term structure** rises: at-the-money volatility of 10.0% (6 days), 11.3% (13 days),
  12.4% (33 days), 13.3% (62 days).
- An unconstrained SVI fit had **butterfly arbitrage in 5 of 6 expiries**. With arbitrage penalties,
  the surface is arbitrage-free at a cost of a slightly looser fit (0.13–0.51 volatility points of error).

![Volatility surface](surface.png)

## Method
1. **Data:** NSE option-chain export, keeping only contracts traded that day.
2. **Forward price:** put-call parity, F = K + (C − P)/df, median over the 6 strikes nearest the money.
   This captures interest rates and dividends without estimating them. Check: call and put implied
   volatilities agree to within 0.1% with F, but differ by 5–8 points if spot is used instead.
3. **Implied volatility:** Black-76 inverted with Brent's method, out-of-the-money options only.
4. **SVI fit:** raw SVI in total variance w(k) = σ²T against log-moneyness k = log(K/F).
5. **No-arbitrage:** penalties for negative density (Gatheral's g(k) < 0) and for total variance falling
   with expiry; expiries fitted nearest first.
6. **Greeks:** Black-76 delta, gamma, vega and theta, using SVI volatilities.

## Example: Greeks, 25-Jan-2027 expiry (33 days, F = 25,684)

| Strike | Type | Vol | Delta | Vega (₹/vol pt) | Theta (₹/day) |
|---|---|---|---|---|---|
| 24,500 | Put | 13.9% | −0.12 | 15.8 | −3.3 |
| 25,500 | Put | 12.3% | −0.41 | 30.0 | −5.6 |
| 25,700 | Call | 12.2% | +0.50 | 30.6 | −5.7 |
| 26,500 | Call | 12.0% | +0.20 | 21.4 | −3.9 |

## Limitations
- Last traded prices are recorded at different times of day, which adds noise (bid/ask quotes would be better).
- The discount factor uses an assumed 6% rate; implied carry looks high (r − q ≈ 7%).
- One day only; how the surface moves over time isn't studied yet.
- Expiries beyond 3 months are excluded because they barely trade.

## Structure
- `src/data.py` – load and clean the option chain
- `src/iv.py` – Black-76, implied volatility, forward from put-call parity
- `src/svi.py` – SVI model, free and arbitrage-free fits
- `src/arb.py` – butterfly and calendar arbitrage checks
- `src/greeks.py` – Black-76 Greeks
- `notebooks/` – analysis
- `notes/` – research log and glossary