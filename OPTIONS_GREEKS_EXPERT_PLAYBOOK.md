# Options Greeks: What Experienced Traders Actually Watch

This is the practical version, not the textbook version.
Greeks are local sensitivities. Real P&L comes from **path**, **vol surface moves**, **time passing**, and **liquidity/regime changes**.

---

## 1) Core truth most beginners miss

Greeks are first-order (and sometimes second-order) approximations around "now":

- Price change approx:
  - `dP ~= Delta*dS + 0.5*Gamma*(dS^2) + Vega*dIV + Theta*dt + Rho*dr + cross-terms`
- This breaks when moves are large, IV regime shifts hard, or skew moves independently.

Experienced traders treat Greeks as a **risk dashboard**, not a forecast.

---

## 2) Delta: directional exposure is not one number

### What pros care about

- **Spot delta vs forward delta** (rates/dividends matter, especially in index/equity with carry).
- **Call delta + put delta != 0** once skew, rates, and dividends are meaningful.
- **Portfolio delta drift** from:
  - Gamma after spot move
  - Charm as time passes
  - Vanna when IV changes

### Practical implications

- A "delta-neutral" book at open is often not neutral by lunch.
- Hedging cadence matters:
  - Over-hedge -> pay spread/fees, bleed edge.
  - Under-hedge -> directional bet you may not intend.

---

## 3) Gamma: the convexity engine

Gamma drives how fast delta changes with spot.

- **Long gamma**:
  - Lose from theta carry
  - Gain from realized movement if you hedge well
- **Short gamma**:
  - Collect theta carry
  - Lose badly in fast, directional, or gappy moves

### Professional view

- Gamma is strongest near ATM and near expiry.
- Short-dated gamma can flip your book risk in minutes.
- Pin risk near strikes at expiry can cause chaotic hedging flows.

---

## 4) Theta: not "free income"

Theta is the cost of convexity / value decay over time.

- Selling options for theta works until realized vol or gap risk overwhelms collected decay.
- Weekend theta is often priced in before the weekend (not magically "extra free").
- Theta is not linear through time; decay accelerates near expiry for ATM options.

Rule of thumb:
- Ask: "What realized vol can this position survive before theta is irrelevant?"

---

## 5) Vega: volatility exposure is regime-dependent

Vega is sensitivity to implied volatility (IV), but traders care about **which IV**:

- Front vs back month (term structure)
- ATM vol vs skew wings
- Event vol (earnings, CPI, FOMC)

### Key expert insights

- Vega P&L is often dominated by **surface shape changes**, not parallel IV shifts.
- Long vega into known events can still lose if event premium is overpriced.
- "Vol crush" is mostly front-end repricing and skew normalization after events.

---

## 6) The "hidden" Greeks that separate advanced traders

### Vanna (`dDelta/dIV`, also `dVega/dSpot`)

- Spot up + IV down (common in equities) can force large dealer hedging flows.
- Critical for understanding post-rally or post-selloff drift in dealer books.

### Charm (`dDelta/dTime`)

- Delta changes just because time passes.
- Large near expiry; causes required hedge adjustments even if spot is flat.

### Volga/Vomma (`dVega/dIV`)

- Vega itself changes as IV moves.
- Essential when trading long convex vol positions (calendars, diagonals, tail hedges).

### Speed / Color / Zomma

- Matter in fast markets and ultra-short maturities.
- If you trade 0DTE/1DTE size, ignoring these is reckless.

---

## 7) Surface dynamics matter more than single-option Greeks

Pros track the full IV surface:

- **Skew**: put wing often richer in equities (crash premium).
- **Smile/convexity**: wings can reprice asymmetrically.
- **Term structure**: contango/backwardation in vol maturities.

If your model assumes sticky-strike but market trades sticky-delta (or vice versa), your hedge and fair value are wrong.

---

## 8) Dealer positioning and flow mechanics (critical in index options)

Even if your option is "fair," flow can dominate short-term price action.

### Gamma regime

- **Dealers long gamma**:
  - Tend to sell rips, buy dips
  - Dampens realized volatility, supports mean reversion
- **Dealers short gamma**:
  - Tend to buy rips, sell dips
  - Amplifies trends, increases realized volatility

### Zero-gamma zone

- Near the estimated "gamma flip" level, market behavior can shift abruptly from pinning to expansion.

### Vanna/charm flow windows

- Spot + IV moves and passage of time can trigger predictable hedge demand/supply into close or around major events.

---

## 9) Rho: ignored until it matters

Rho is small for short-dated options, but meaningful for:

- LEAPS
- Rate-sensitive assets
- Macro shocks where rates repricing is violent

Ignoring rho in long-dated structures is lazy risk management.

---

## 10) Greek interaction matrix (how books really move)

Experienced traders never look at one Greek in isolation:

- **Delta-Gamma**: directional + convexity path dependence
- **Gamma-Theta**: carry vs movement trade-off
- **Vega-Vanna**: spot/vol coupling
- **Vega-Volga**: second-order vol convexity
- **Charm-Gamma**: hedge pressure into expiry

Your edge is often in anticipating these interactions better than headline-flow traders.

---

## 11) Position archetypes and what actually risks them

### Short strangle / iron condor

- Looks great on theta until:
  - Realized vol expansion
  - Skew steepening
  - Gap through short strike

### Long straddle/strangle

- Needs movement or vol expansion soon.
- Dies by theta bleed if realized vol disappoints.

### Calendar/diagonal

- Primarily term-structure and volga/vanna trade, not just "theta."

### Vertical spread

- Mostly directional with bounded gamma/theta profile.
- Still sensitive to skew at entry/exit.

---

## 12) Execution realities pros obsess over

- Bid/ask spread and slippage can erase "model edge."
- Liquidity cliffs appear near open/close and around events.
- American early exercise risk (dividends/carry) can alter expected payoff.
- Assignment risk in short options is operational risk, not just P&L math.

If you cannot estimate execution cost distribution, your backtest is fantasy.

---

## 13) Risk management rules used by experienced desks

1. **Set Greek limits at portfolio level**, not per-leg only.
2. **Stress test non-linear moves**:
   - Spot +/-1%, +/-2%, +/-5%
   - IV parallel and skew twist shocks
   - Gap + liquidity widening
3. **Track realized vs implied vol spread** continuously.
4. **Predefine adjustment triggers** (delta bands, vol triggers, loss limits).
5. **Size for gap risk**, not average day variance.
6. **Know event calendar** (earnings, macro prints, rebalances, expiries).
7. **Do not run short-gamma leverage you cannot hedge in a halt/gap scenario.**

---

## 14) Common mistakes that blow up "smart" options traders

- Confusing high probability of small gain with high expected value.
- Selling wings "because they are expensive" without tail risk funding.
- Treating IV rank as a standalone signal.
- Ignoring correlation breakdown in multi-name books.
- Hedging mechanically without regard to liquidity regime.
- Running 0DTE size with end-of-day assumptions from normal sessions.

---

## 15) Fast decision checklist (daily)

Before placing/holding size, answer:

1. What is my net Delta, Gamma, Theta, Vega, Vanna, Charm?
2. Where is my biggest loss under a 2-sigma spot move + vol expansion?
3. Is dealer positioning likely to dampen or amplify movement today?
4. What event can invalidate my assumptions in one print?
5. If I am wrong immediately, what is my adjustment plan?

If you cannot answer all five quickly, your size is too big.

---

## Bottom line

The real game is not "predict direction." It is managing **nonlinear risk** across spot, time, volatility, and liquidity.

The traders who last:
- Respect gamma risk,
- Understand surface mechanics,
- Hedge with intent (not habit),
- And size so they survive the move they did not forecast.
