# Options Strategy Playbook (Simple Words)

This is a practical guide for real trading decisions.
No fancy math, no theory dump.

---

## 1) Greeks in plain English

- **Delta** = direction exposure  
  If stock goes up $1, how much your option value changes.
- **Gamma** = how fast delta changes  
  Higher gamma means risk can change very fast.
- **Theta** = time decay  
  Time passing helps option sellers, hurts option buyers.
- **Vega** = volatility (IV) exposure  
  If IV goes up, option prices usually go up.
- **Rho** = interest rate sensitivity  
  Usually small for short-term trades.

If you remember only one thing:
**Delta tells current risk. Gamma tells how quickly risk can explode.**

---

## 2) Rules that save accounts

1. Never enter a trade without a max loss plan.
2. Keep position size small enough to survive a gap.
3. Do not hold short options into big events unless that is the plan.
4. Take profits faster than you think for option selling.
5. Cut losers earlier than you want for option buying.
6. Close most short options before expiry week chaos.

Hard rule:
**If one trade can ruin your month, your size is too big.**

---

## 3) Strategy cards (simple and practical)

## A) Long Call (buy call)

**What it is:** You pay premium to bet price goes up.  
**Best for:** Strong bullish move in limited time.

### Main Greeks
- Positive delta (you win if price rises)
- Positive gamma (good if move accelerates)
- Negative theta (time hurts daily)
- Positive vega (IV up helps)

### Good when
- You expect a fast upside move.
- IV is not too expensive.

### Bad when
- Stock moves slowly.
- IV drops after you buy.

### Simple management
- If premium loses ~40-50%, reduce or exit.
- If trade works quickly, take partial profits.
- Don’t wait for expiry hoping for miracle recovery.

---

## B) Long Put (buy put)

**What it is:** You pay premium to bet price goes down.  
**Best for:** Bearish move or portfolio hedge.

Same behavior as long call, but direction is opposite.

### Simple management
- Treat it like insurance: buy when needed, not after crash already happened.
- If market stabilizes and IV drops, exit faster.

---

## C) Covered Call

**What it is:** Own stock + sell call against it.  
**Best for:** Mildly bullish or sideways market.

### Main Greeks
- Still long delta (from stock)
- Positive theta (from short call)
- Negative upside beyond strike (you cap gains)

### Good when
- You want income and can accept capped upside.

### Bad when
- Stock has breakout potential.

### Simple management
- Sell calls at strikes where you are happy to sell stock.
- If stock runs up hard, decide: roll call or let assignment happen.

---

## D) Cash-Secured Put (sell put with cash ready)

**What it is:** You get premium to potentially buy stock lower.  
**Best for:** You want to own the stock at lower price.

### Main Greeks
- Positive theta
- Positive delta (bullish-ish)
- Negative gamma (fast drops hurt)

### Good when
- You genuinely want the shares.

### Bad when
- You only want premium but hate assignment risk.

### Simple management
- Pick strike where owning stock is acceptable.
- If put value doubles, respect risk and adjust/exit.

---

## E) Bull Call Spread (debit spread)

**What it is:** Buy call + sell higher strike call.  
**Best for:** Controlled bullish view with defined risk.

### Why traders like it
- Cheaper than naked long call.
- Max loss and max gain are known.

### Trade-off
- Profit is capped.
- Big moon move does not pay beyond upper strike.

### Simple management
- Use when target price is clear.
- Take profits if spread reaches most of max value early.

---

## F) Bear Put Spread (debit spread)

Same logic as bull call spread, but bearish direction.

Use when you expect downside but want defined risk and lower premium outlay than naked long put.

---

## G) Iron Condor

**What it is:** Sell OTM call spread + sell OTM put spread.  
**Best for:** Sideways, low-volatility market.

### Main Greeks
- Positive theta (time helps)
- Negative gamma (big move hurts)
- Usually negative vega (IV rise hurts)

### Good when
- IV is elevated and expected to calm down.

### Bad when
- Trend day / breakout / macro event shock.

### Simple management
- Take profit around 40-60% of max credit.
- If tested on one side, adjust early (don’t freeze).
- Keep width and size small enough for worst-case loss.

---

## H) Short Strangle (advanced)

**What it is:** Sell naked OTM call + naked OTM put.  
**Best for:** Experts with strict risk controls.

### Reality check
- Collects premium often.
- Rare large moves can create very large losses.

### Strong opinion
For most traders, this is oversized risk.
Use defined-risk spreads unless you truly manage portfolio margin and tail risk.

### Simple management
- Keep tiny size.
- Have hard stop/adjustment rules before entry.
- Avoid major event windows unless intentional.

---

## I) Long Straddle (buy ATM call + buy ATM put)

**What it is:** Bet on big move, either direction.  
**Best for:** Event where move may exceed implied move.

### Main Greeks
- Near delta-neutral at entry
- High gamma, high theta
- Long vega

### Good when
- You expect a very large move soon.

### Bad when
- Move is smaller than market priced.
- IV crush after event is severe.

### Simple management
- Time is your enemy: this is a short-holding-period trade.
- Exit quickly if move does not start.

---

## J) Calendar Spread (sell near-term, buy longer-term same strike)

**What it is:** Trade time difference between two expiries.  
**Best for:** View on term structure / IV differences.

### Plain-English behavior
- You want near-term option to decay faster than back-month.
- Usually benefits from stable spot around strike (at first).

### Risk
- Big spot move can hurt structure shape.
- Event timing can break thesis.

### Simple management
- Match setup to event calendar.
- Do not treat it like a simple theta trade only.

---

## K) Protective Put (own stock + buy put)

**What it is:** Insurance for your stock position.  
**Best for:** Keeping upside but limiting crash risk.

### Strong opinion
This is one of the cleanest ways to sleep at night in uncertain markets.

### Trade-off
- Insurance costs money (theta bleed).

### Simple management
- Buy protection before panic, not during peak fear when puts are expensive.
- Roll protection as expiry approaches.

---

## L) 0DTE / 1DTE trading (ultra short-term)

**What it is:** Expiring options with very fast Greek changes.

### Truth
- Can produce fast gains.
- Can also destroy accounts quickly.

### Why risky
- Gamma and theta are extreme.
- One candle can flip P&L hard.
- Slippage is often underestimated.

### Rules
- Use very small size.
- Predefine stop, target, and max daily loss.
- Stop trading after hitting daily loss limit.

---

## 4) Easy adjustment framework (if-then)

- **If short option premium doubles:** reduce/close/roll. Do not "hope."
- **If long option loses 40-50% with thesis unchanged:** cut or roll time.
- **If trade reaches 50% of max possible gain quickly:** take profit.
- **If market regime changes (range -> trend):** reduce short gamma trades.
- **If IV regime changes (low -> high fast):** recheck all short vega exposure.

---

## 5) One-page daily checklist

Before trading:

1. What is my directional view (up/down/sideways)?
2. Is implied volatility cheap, fair, or expensive?
3. Any event today/tomorrow that can shock price?
4. What is my max loss per trade?
5. What is my net portfolio delta, gamma, theta, vega?
6. What exact condition makes me exit?

After trading:

1. Did I follow rules or improvise emotionally?
2. Were losses from bad idea or bad sizing?
3. What will I do differently tomorrow?

---

## 6) Which strategy fits which market (quick map)

- **Strong uptrend:** long calls, bull call spreads, cash-secured puts on pullbacks
- **Strong downtrend:** long puts, bear put spreads, protective puts
- **Sideways calm market:** iron condor, covered calls, calendars
- **Big event with possible large move:** long straddle/strangle (if implied move is underpriced)
- **High fear / unstable regime:** smaller size, defined risk spreads, protective hedges

---

## 7) Final message (simple and direct)

Most option losses come from:
- too much size,
- no exit rule,
- ignoring gamma risk,
- and holding through events blindly.

Use strategies that match market regime.
Keep risk defined whenever possible.
Survive first, scale later.
