## Data and implied volatility
- Data: NSE market-watch export of the full Nifty option chain for 23-Dec-2026 (about 1,700 contracts;
  spot 25,526). Kept only contracts that traded today (volume > 0), so no stale prices.
- Forward per expiry from put-call parity: F = K + (C − P)/df, median over the 6 strikes nearest the money,
  df = e^(−0.06T). For 25 Jan, six strikes gave F within ±3 points: F = 25,684.
- Check: with F, call and put implied volatilities at the same strike agree to within 0.1%. With spot S they
  differ by 5–8 points, so the forward is correct and S is not.
- Forwards imply r − q ≈ 7%/year, higher than expected. Possible causes: real cost of carry, and last traded
  prices recorded at different times of day.
- Implied volatility from Black-76 using brentq, out-of-the-money options only, 6 expiries up to 3 months.
- Findings: clear put skew; the 6-day expiry has the steepest smile (10% at the money, 30% at k = −0.10);
  at-the-money volatility rises with expiry: 10.0% (29 Dec) → 11.3% → 12.4% (25 Jan) → 13.3% (23 Feb).

## SVI fit and arbitrage checks
- Fitted raw SVI in total variance w = σ²T, using −0.10 < k < 0.08 and prices of at least ₹1.
- Free fit: errors of 0.13–0.28 volatility points, but parameters were poorly identified (ρ ≈ +0.96 with the
  smile's bottom outside the data), and 5 of 6 expiries had butterfly arbitrage (smallest g down to −2.2),
  plus 2 calendar violations.
- Arbitrage-free fit: penalties for g(k) < 0 on −0.3 < k < 0.3 and for calendar crossings over the traded range,
  m bounded inside the data, expiries fitted nearest first. Result: no arbitrage (beyond rounding),
  ρ between −0.21 and +0.48, errors of 0.13–0.51 volatility points.
- Trade-off: a slightly looser fit in exchange for a surface that can't be arbitraged.

## Greeks and surface
- Black-76 Greeks using SVI volatilities. 25 Jan at-the-money call (25,700): delta 0.50, vega ₹30.6 per
  volatility point, theta −₹5.65/day. Gamma, vega and theta peak at the money.
- 3D surface: total variance interpolated linearly in time between expiries, which keeps it calendar-arbitrage-free.

## Next
- Repeat over many days to study how the skew moves with Nifty (skew dynamics).
- Compare implied volatility with later realised volatility (variance risk premium).