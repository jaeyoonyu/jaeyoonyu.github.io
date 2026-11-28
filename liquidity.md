---
layout: page
title: "Stocks, Rates and Liquidity"
permalink: /liquidity/
---
<!-- Written by _code/liquidity.py; do not edit by hand. Last run 2026-11-28 18:14 UTC. -->
<div class="lq" markdown="1">
<style>
.lq table { display: table !important; overflow: visible !important; width: auto !important; max-width: 100%;
  border-collapse: collapse; font-size: .85em; line-height: 1.35; box-shadow: none !important; margin: .4em 0 1.1em; }
.lq th, .lq td { padding: .3em .6em; text-align: right; border: 0; box-shadow: none !important; }
.lq tr:nth-child(odd) td, .lq tr:hover td { background: none; }
.lq thead th { border-bottom: 1px solid rgba(128,128,128,.45); vertical-align: bottom; }
.lq tbody tr + tr td, .lq tbody tr + tr th { border-top: 1px solid rgba(128,128,128,.15); }
.lq tbody th, .lq thead th:first-child, .lq td.l { text-align: left; }
.lq img { max-width: 100%; border: 1px solid rgba(128,128,128,.25); border-radius: 4px; }
.lq .box { border-left: 4px solid #1f9e74; padding: .5em .9em; margin: .8em 0 1.2em; background: rgba(31,158,116,.06); }
.lq .note { font-size: .78em; opacity: .75; }
.lq .scroll { overflow-x: auto; }
@media (max-width: 640px) { .lq table { font-size: .72em; } .lq th, .lq td { padding: .25em .3em; } }
</style>

How have stock prices moved with interest rates and with the money the Federal Reserve puts into, and takes out of, the financial system? One chart, 2008 to today, and what each line means.

<div class="box"><b>Latest:</b> policy rate <b>3.88%</b> · 10-year Treasury yield <b>4.85%</b> (Nov 25, 2026) ·
Fed total assets <b>$6.73 trillion</b> (peak $8.97 trillion, Apr 2022) · Treasury General Account <b>$0.90 trillion</b> ·
reverse repo <b>$0.00 trillion</b> · net liquidity <b>$5.83 trillion</b> (Nov 25, 2026) · M2 <b>$23.5 trillion</b> (Oct 2026).<br>
Since January 2008, SPY has grown 7.1× and QQQ 15.0× (dividends reinvested).</div>

![SPY, QQQ, interest rates and liquidity](/assets/images/liquidity/liquidity.png)

## How to read the chart

All three panels share the same time axis. The shading marks what the Fed was doing with its balance sheet:
**green = quantitative easing (QE)**, when the Fed buys bonds and adds money to the system (QE1–QE3 in 2008–2014, and again in 2020–2022);
**red = quantitative tightening (QT)**, when it lets its bonds mature without replacing them and takes money out (2017–2019 and 2022–2025).

### ① Stocks and net liquidity

- **Blue (SPY) and purple (QQQ)** are prices with dividends reinvested, set to 100 in January 2008 (left axis, log scale so equal percentage moves look the same size).
- **Green is net liquidity** (right axis, $ trillion): the money the Fed has created that is actually circulating in the financial system. It is defined below.
- When liquidity jumped, stocks rebounded hard: the QE1 step in 2009 and the COVID step in 2020.
- In 2022 both fell together: rate hikes and QT hit at the same time.
- From 2023 the link loosened: net liquidity moved sideways around $6 trillion while stocks kept climbing, driven more by earnings (and the AI boom) than by new money.

### ② Interest rates

- **Red is the federal funds rate**, the short-term rate the Fed sets directly, which is why it moves in steps.
- **Orange is the 10-year Treasury yield**, set by the market. It anchors mortgage and loan rates and the discount rate used to value stocks.
- **Shaded red** marks an inversion, the 10-year yield below the policy rate: markets expect rates to fall, usually because they expect the economy to slow.
- The policy rate sat near 0% in 2009–2015 and 2020–2021: money was almost free.
- In 2022 the Fed raised it from 0% to above 5% in about a year, the fastest increase in decades, which is the main reason stocks fell that year. The inversion that followed lasted through 2024.
- Now the policy rate is down to 3.88% while the 10-year yield is 4.85%: short-term rates have come down but long-term rates have not followed, which weighs on stock valuations.

### ③ Where the money sits

- **Black is the Fed's total assets**: what it has bought (mostly bonds). Buying adds money to the system; letting bonds run off removes it.
- **The shaded areas at the bottom are money parked at the Fed**, not circulating: red is the Treasury General Account (the government's deposit account at the Fed), orange is the reverse repo facility (cash that money market funds and others lend the Fed overnight).
- **Green is net liquidity** = black − red − orange (the same line as in panel ①). **Dashed gray is M2**, all the money households and businesses hold (right axis).
- Fed assets grew from $0.92 trillion in January 2008 to $8.97 trillion in April 2022, shrank under QT to $6.54 trillion in December 2025, and are $6.73 trillion now.
- **The hidden cushion of 2022–2025:** the Fed's assets fell by about $2.43 trillion, yet net liquidity barely moved, because about $2.55 trillion that had piled up in the reverse repo (daily peak December 2022) flowed back into the market and offset the tightening. The cushion is now used up: the reverse repo is at $0.00 trillion.
- M2 fell in 2022–2023, from $21.8 to $20.7 trillion, a rare decline, and is now at a record $23.5 trillion. In 2020–2021 it grew as much as 27% in a year.

**In one line:** from 2008 to 2022, "the Fed adds money, stocks rise; it takes money out, stocks fall" fit well. Since 2023, stocks have risen on earnings while liquidity stood still. Today short-term rates are falling while long-term rates rise, and the reverse-repo cushion that softened QT is gone.

## The terms

### M2: all the money people and businesses hold

Cash, checking and savings deposits, small time deposits and retail money market funds: money you can spend right away. Stocks, bonds and houses are not included, because they have to be sold first. M2 is **$23.5 trillion**. Because a bank loan becomes someone else's deposit, M2 usually grows with the economy.

### Net liquidity: the Fed's money that is actually in the market

> **Net liquidity = Fed total assets − Treasury General Account − reverse repo**

| | Latest |
|---|---|
| Fed total assets: money the Fed has put in by buying bonds | $6.73 trillion |
| − Treasury General Account: taxes and bond proceeds the government keeps at the Fed | $0.90 trillion |
| − Reverse repo: cash parked at the Fed overnight | $0.00 trillion |
| **= Net liquidity** | **$5.83 trillion** |

Think of the Fed as a water main. Net liquidity is the water actually flowing through the pipes: what the main has pumped out, minus what sits in the government's tank (TGA) and in a holding basin (reverse repo).

| | M2 | Net liquidity |
|---|---|---|
| Measures | money in the real economy (households, businesses) | money in the financial system (banks, investors) |
| Published | monthly, with a lag of weeks | weekly |
| Link to stocks | slow, long-run | faster; often moves with stocks |

Net liquidity is not an official Fed statistic; analysts compute it from FRED data. It is one indicator, not a rule.

### What the Fed owns

![The Fed's assets by type](/assets/images/liquidity/fed-assets.png)

Mostly bonds. **Treasury securities** are the government's debt; **mortgage-backed securities (MBS)** are bonds built from home loans, which the Fed only began buying in 2008 to support the housing market.

<div class="scroll"><table><thead><tr><th></th><th>Total assets</th><th>Treasuries</th><th>MBS</th><th>Other</th></tr></thead><tbody><tr><th>Jan 2008, before the crisis</th><td>$0.92 trillion</td><td>$0.74 trillion</td><td>$0.00 trillion</td><td>$0.18 trillion</td></tr><tr><th>Apr 2022, the peak</th><td>$8.97 trillion</td><td>$5.76 trillion</td><td>$2.74 trillion</td><td>$0.46 trillion</td></tr><tr><th>Nov 2026, latest</th><td>$6.73 trillion</td><td>$4.59 trillion</td><td>$1.87 trillion</td><td>$0.27 trillion</td></tr></tbody></table></div>

The Fed owns only part of the government's debt; most Treasuries are held by banks, pension funds, foreign governments and individual investors.

### How QE and QT work

**QE.** The Fed buys a bond from a bank and pays with newly created money: a deposit (reserves) in the bank's account at the Fed. The bank swapped a bond for cash it can use, so money in the system rises, and so do the Fed's assets.

**QT is the reverse, and the money disappears.** The Fed does not sell its bonds or sit on cash; it simply stops replacing bonds when they mature:

1. A $100 Treasury held by the Fed matures. Under QT the Fed does not buy a new one.
2. To repay it, the government sells a new $100 bond to investors; their $100 moves into the TGA.
3. The government pays the Fed $100 from the TGA.
4. The Fed deletes both sides of its books: the $100 bond (asset) and the $100 it received (liability). The money no longer exists anywhere.

| | Before | After |
|---|---|---|
| Fed's assets | $100 bond | nothing |
| Investor | $100 cash | $100 new bond |
| Money in the system | $100 | **$0** |

To avoid shocking markets the runoff is capped each month (from September 2022, up to $60 billion of Treasuries and $35 billion of MBS); the caps were lowered in 2024 and 2025 and the runoff ended at the end of 2025.

### How the reverse repo works

The overnight reverse repo facility (ON RRP) lets money market funds and other institutions **lend cash to the Fed overnight, against Treasuries as collateral, and earn interest**:

1. In the afternoon, a money market fund sends the Fed $10 billion; the Fed hands over $10 billion of Treasuries as collateral.
2. Next morning the Fed takes the bonds back and returns the $10 billion plus a day's interest.
3. The fund can repeat this every day.

It is "reverse" from the Fed's side: the Fed sells a bond and buys it back the next day. Money market funds use it because, unlike banks, they cannot hold reserves at the Fed. They compare rates: when the reverse repo rate is above Treasury bill yields, cash piles up at the Fed; when bills pay more, cash leaves to buy bills. For the Fed, the facility sets a floor under short-term rates: no one lends for less than they could get, risk-free, from the Fed.

**What happened in 2021–2025:** after COVID QE and stimulus, cash was plentiful and bills were scarce, so the reverse repo swelled to $2.55 trillion (December 2022). Once the debt ceiling was resolved in June 2023, the Treasury issued a flood of bills paying more than the reverse repo, and the money moved out, through the government, back into the market, until the facility was nearly empty by 2025. That is how QT removed over $2 trillion from the Fed's balance sheet with little change in net liquidity.

<p class="note">Data: FRED (Federal Reserve Bank of St. Louis): WALCL, TREAST, WSHOMCB, WTREGEN, RRPONTSYD, M2SL, DFF, DGS10; Yahoo Finance for SPY and QQQ.
Prices and rates to Nov 27, 2026; Fed balance sheet to Nov 25, 2026; M2 to October 2026.
Correlation is not causation, and this is an explanation of data, not investment advice.</p>

See also: [Market snapshot](/test/#market-snapshot) · [QQQ: Buying the Halvings](/halving-qqq/) · [TQQQ: Buying the Halvings](/halving-tqqq/)

</div>
