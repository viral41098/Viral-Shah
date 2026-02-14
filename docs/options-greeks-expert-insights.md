## Greeks: the stuff experienced options traders actually care about

Greeks are **partial derivatives of option price** with respect to inputs (spot, vol, time, rates, dividends, …). In practice they are **risk reports**, not physics constants. The biggest edge is knowing when the reported numbers are *wrong for the trade you’re actually running*.

What follows is the “you only learn this by bleeding” layer: **model risk, regime shifts, surface dynamics, and hedging flows**.

---

## 1) Your Greeks are only as good as your model *and* your surface assumptions

- **There is no such thing as “the Greek.”** There are *model Greeks* (Black–Scholes, local vol, stochastic vol, jump diffusions) and *broker/platform Greeks* (often Black–Scholes with a few hacks).
- **Equities/index options live on a volatility surface, not a single IV.** Your platform’s “vega” is usually a derivative w.r.t. a *single* implied vol number. Real risk is w.r.t. **surface moves**: parallel shift, skew twist, smile change, and **sticky-delta vs sticky-strike** behavior.
- **Sticky-strike vs sticky-delta** (this matters more than most people admit):
  - **Sticky-strike**: IV at a given strike stays roughly the same when spot moves (common as a first approximation for short-term equity options).
  - **Sticky-delta**: IV at a given delta stays roughly the same (often closer for FX, sometimes for index regimes).
  - Your **delta/gamma** and especially **vanna** exposure changes materially depending on which assumption is closer today.
- **Forward matters, not spot.** For anything with dividends / rates / borrow:
  - Use \(F\) (forward) and correct carry; otherwise your delta/ATM definition will be off.
  - “ATM” is ambiguous: **spot ATM**, **forward ATM**, **delta ATM** are different.

Takeaway: treat any single-number Greek printout as **a starting point**, not a risk limit.

---

## 2) Delta: it’s a hedge ratio, not a direction bet

What pros know:

- **Delta is path-dependent once you start hedging.** If you hedge delta, your P/L becomes dominated by gamma/vol/hedging slippage, not the original delta.
- **Delta is “what you hedge,” not “what will happen.”** In fast markets, delta can gap; your realized hedge will differ from theoretical.
- **Delta is not stable near events.** Into earnings/FOMC/CPI, implieds and skew can move with spot, turning “delta-neutral” into a directional position via **vanna** and **skew dynamics**.
- **Use cash delta** to size risk:
  - **Cash delta** \(\approx \Delta \times S \times \text{contracts} \times \text{multiplier}\).
  - “0.20 delta” means nothing without spot and size.

Red flag: if someone talks about delta without specifying **spot/forward, surface regime, and hedge rule**, they’re hand-waving.

---

## 3) Gamma: it’s your “speed” risk and your scalping engine

Gamma is the sensitivity of delta to spot. In real trading it dictates:

- **How violently your position’s directional exposure changes.**
- **Whether you can harvest realized vol** (long gamma) or you get harvested (short gamma).

Experienced-trader realities:

- **Gamma is concentrated near ATM and near expiry.** That’s why short-dated ATM options can look like “free theta” until they don’t.
- **Long gamma isn’t automatically profitable.** You only win if:
  - Realized volatility (net of costs) **exceeds** implied you paid, *and*
  - You can hedge efficiently (liquidity, spreads, impact).
- **Short gamma is short convexity.** Your losses accelerate in trends and gaps. That’s the whole point: you’re selling insurance.
- **Gamma + liquidity** is the real risk. Short gamma in a liquid underlying is one thing; short gamma in something that gaps is another.

Rule of thumb: if you’re short gamma, you’re running a business that must control **tail risk + execution**. If you’re not explicitly managing both, you’re guessing.

---

## 4) Theta: it’s not “income,” it’s the carry you receive for warehousing convexity/vol risk

Pros think about theta as **expected decay under your pricing assumptions**, not as rent.

- **Theta and gamma are married.** Most retail “theta strategies” are just **short gamma** strategies with a nicer story.
- **Your theta can flip** if vol is rising or skew is moving against you (because vega/vanna/charm effects dominate).
- **Weekend theta is a trap.** Markets don’t price time linearly; event risk and vol-of-vol can keep options bid through “dead time.”

If your strategy explanation is “theta will pay me,” you don’t yet have a strategy—you have a hope.

---

## 5) Vega: you’re usually trading the surface, not a single IV point

Vega is sensitivity to implied volatility. The experienced layer:

- **Vega is term-structured.** Short-dated vol can collapse while back-month vol rises (or vice versa). A single “portfolio vega” number hides that.
- **Vega is strike-structured.** Skew shifts can hurt one wing while helping the other. Your *net vega* may look small while your **skew vega** is huge.
- **Events break naive vega thinking.** Into earnings, you’re not trading “vol”; you’re trading **event distribution + variance risk premium + gap risk**.
- **Vega is not P/L linear** in big moves because of **volga (vomma)** and surface repricing.

Practical recommendation: track vega by **tenor bucket** and **delta/strike bucket** (e.g., 25Δ put wing, ATM, 25Δ call wing).

---

## 6) The “second-order Greeks” are where most surprise P/L comes from

If you only monitor delta/gamma/theta/vega, you will still get blindsided.

### Vanna (spot–vol cross sensitivity)
Vanna captures how your delta changes when implied vol changes (and/or how vega changes when spot moves).

Why it matters:

- **The common pain trade:** spot up + IV down (or spot down + IV up) changes your effective directional exposure even if you started “delta-neutral.”
- Vanna is big around **ATM**, and for **not-too-short** expiries (enough time for vol sensitivity to matter).
- It’s the key to understanding **dealer hedging flows** in index land: spot moves can mechanically change aggregate delta exposure due to vanna, affecting hedging demand.

### Charm (delta decay over time)
Charm is how delta changes as time passes (holding spot/vol fixed in the model).

Why it matters:

- Near expiry, charm can be huge: your “delta-neutral” book drifts directional **without spot moving**.
- Charm is a big part of **pin risk** and “why did we get long/short late in the day?”

### Volga/Vomma (convexity to vol)
Volga measures how vega changes when vol changes.

Why it matters:

- Vol jumps don’t just hit you with vega—they change vega itself.
- Selling vol into a vol spike can be fatal because your exposure is **nonlinear**.

### Speed / Color (gamma dynamics)
You don’t need to memorize names; you need to know the effect:

- In short-dated options, **gamma itself moves fast** with spot and time.
- That’s why 0DTE books can feel stable… then become unhedgeable quickly.

---

## 7) Greeks are local. Your risk is global.

Greeks are derivatives at a point. Real markets move across points.

What experienced traders do instead of worshipping Greeks:

- **Scenario grids**: spot ±X%, vol ±Y vols, skew twists, time roll, event jump.
- **P/L attribution**: realized hedging P/L vs implied carry, vol re-mark, skew re-mark.
- **Stress tests** for gaps and limit moves (especially if short gamma).

If you can’t explain your book’s P/L under “spot down 3%, vol up 6 points, skew steepens,” your Greeks aren’t giving you control.

---

## 8) Hedging is where theory meets reality (and where most strategies die)

Two positions with identical Greeks can have totally different outcomes depending on hedge rules and execution.

- **Discrete hedging** (you hedge periodically, not continuously) creates slippage vs theoretical gamma scalping.
- **Transaction costs** set the true break-even between implied and realized vol for long gamma.
- **Liquidity regime changes** (wide spreads, thin books) are effectively “volatility multipliers” for short gamma risk.
- **Vol and spot aren’t independent** (skew dynamics): a “delta hedge” can import vega/vanna risk.

Hard truth: many “backtests” assume frictionless, continuous hedging and therefore overstate edge.

---

## 9) Dealer positioning and “Greek walls” can dominate short-term price action

This is market-structure, not a law of nature—but it matters when it matters.

- Aggregated dealer **gamma exposure** can create zones where hedging flows dampen moves (positive gamma) or amplify moves (negative gamma).
- Near large open interest strikes, you can see **pinning** dynamics into expiration.

Do not trade this blindly. Treat it as a **conditional overlay**: it can help explain why price action feels “magnetic” or “slippery” around certain levels.

---

## 10) Practical checklist (what to ask before you put a trade on)

- **What are you *actually* long/short?**
  - Long/short convexity (gamma)?
  - Long/short implied vol (vega) and where on the surface?
  - Long/short skew (put wing vs call wing)?
  - Long/short vanna/charm into a known event?
- **What is your hedge rule?**
  - Delta hedged? How often? With what instrument? What’s the cost model?
- **What regime are you assuming for the surface?**
  - Sticky-delta or sticky-strike today?
  - How does skew behave when spot moves in this product?
- **Where does your P/L come from?**
  - Carry (theta) vs realized hedging vs vol re-mark vs skew re-mark.
- **What kills you?**
  - Gap risk, vol spike, skew crash/steepen, liquidity drying up, correlation breaks.

If you can answer those in one page, you’re trading. If not, you’re collecting lottery tickets with better vocabulary.

