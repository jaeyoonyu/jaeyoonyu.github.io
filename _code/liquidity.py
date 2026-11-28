"""Stocks, rates and liquidity: writes liquidity.md (/liquidity/, linked from the Test page) and
its figures in assets/images/liquidity/.

Data, fetched at run time:
  FRED (St. Louis Fed): WALCL (Fed total assets), TREAST (Treasuries held), WSHOMCB (MBS held),
    WTREGEN (Treasury General Account), RRPONTSYD (overnight reverse repo), M2SL (M2),
    DFF (effective fed funds rate), DGS10 (10-year Treasury yield)
  Yahoo Finance via FinanceDataReader: SPY and QQQ adjusted closes (dividends reinvested)
Net liquidity = Fed total assets - TGA - reverse repo (weekly, Wednesday levels).

Run from the repo root:  python _code/liquidity.py
"""
import io
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

import FinanceDataReader as fdr
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "images" / "liquidity"
START = "2008-01-01"
# Fed balance-sheet regimes shaded on every panel: QE (buying) and QT (letting bonds run off)
QE = [("2008-11-25", "2010-03-31", "QE1"), ("2010-11-03", "2011-06-30", "QE2"),
      ("2012-09-13", "2014-10-29", "QE3"), ("2020-03-15", "2022-03-09", "COVID QE")]
QT = [("2017-10-01", "2019-07-31", "QT1"), ("2022-06-01", "2025-11-30", "QT2")]
C = {"spy": "#2a78d4", "qqq": "#8a5cc9", "net": "#1f9e74", "ff": "#d6532c", "t10": "#e3a23b",
     "fed": "#333", "tga": "#b03a2e", "rrp": "#e08a1e", "m2": "#7a7a7a", "tsy": "#2a78d4", "mbs": "#e3a23b", "oth": "#9a9a9a"}

plt.rcParams.update({"axes.spines.top": False, "axes.grid": True, "grid.alpha": .22, "font.size": 11,
                     "axes.unicode_minus": False, "text.parse_math": False, "figure.facecolor": "white"})


def fred(series):
    with urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}", timeout=60) as r:
        s = pd.read_csv(io.BytesIO(r.read()), index_col=0, parse_dates=True).iloc[:, 0]
    return pd.to_numeric(s, errors="coerce").dropna()


def load():
    t = lambda s: fred(s) / 1e6  # millions of dollars -> trillions
    wk = pd.DataFrame({"fed": t("WALCL"), "tga": t("WTREGEN"), "tsy": t("TREAST"), "mbs": t("WSHOMCB")}).dropna()
    rrp = fred("RRPONTSYD") / 1e3  # billions -> trillions, daily
    wk["rrp"] = rrp.reindex(wk.index, method="ffill").fillna(0)
    wk["net"] = wk.fed - wk.tga - wk.rrp
    wk["oth"] = wk.fed - wk.tsy - wk.mbs
    px = pd.DataFrame({s: fdr.DataReader(s, "2007-01-01")["Adj Close"] for s in ("SPY", "QQQ")}).dropna()
    return dict(wk=wk[START:], px=px[START:], m2=(fred("M2SL") / 1e3)[START:], rrp=rrp[START:],
                ff=fred("DFF")[START:], t10=fred("DGS10")[START:])


def shade(ax, label=False):
    for spans, color, ink in ((QE, "#1f9e74", "#1f7a5e"), (QT, "#d6532c", "#b03a2e")):
        for a, b, n in spans:
            a, b = pd.Timestamp(a), pd.Timestamp(b)
            ax.axvspan(a, b, color=color, alpha=.07, lw=0)
            if label:
                ax.text(a + (b - a) / 2, 1.01, n, transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                        fontsize=9.5, color=ink, fontweight="bold")


def fig_main(d, path):
    wk, px, m2, ff, t10 = d["wk"], d["px"], d["m2"], d["ff"], d["t10"]
    idx = px / px.iloc[0] * 100
    fig, axs = plt.subplots(3, 1, figsize=(14, 14), sharex=True, gridspec_kw={"height_ratios": [1.35, .8, 1], "hspace": .14})
    ax = axs[0]
    shade(ax, True)
    ax.semilogy(idx.index, idx.SPY, color=C["spy"], lw=1.4, label=f"SPY (S&P 500)  {idx.SPY.iloc[-1]:,.0f}")
    ax.semilogy(idx.index, idx.QQQ, color=C["qqq"], lw=1.4, label=f"QQQ (Nasdaq-100)  {idx.QQQ.iloc[-1]:,.0f}")
    ax.set_ylabel("Price, Jan 2008 = 100 (dividends reinvested, log)")
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    a2 = ax.twinx()
    a2.plot(wk.index, wk.net, color=C["net"], lw=2, alpha=.85, label=f"Net liquidity (right)  ${wk.net.iloc[-1]:.2f}T")
    a2.set_ylabel("Net liquidity ($ trillion)", color=C["net"])
    a2.tick_params(axis="y", colors=C["net"])
    a2.grid(False)
    a2.set_ylim(0, 7.8)
    h, h2 = ax.get_legend_handles_labels(), a2.get_legend_handles_labels()
    ax.legend(h[0] + h2[0], h[1] + h2[1], loc="upper left", frameon=False, fontsize=10.5)
    ax.set_title("① Stocks and net liquidity (Fed assets - Treasury General Account - reverse repo)",
                 loc="left", fontsize=13.5, fontweight="bold", pad=18)

    ax = axs[1]
    shade(ax)
    ax.plot(ff.index, ff, color=C["ff"], lw=1.6, label=f"Fed funds rate (policy rate)  {ff.iloc[-1]:.2f}%")
    ax.plot(t10.index, t10, color=C["t10"], lw=1.3, label=f"10-year Treasury yield  {t10.iloc[-1]:.2f}%")
    j = pd.concat([ff, t10], axis=1).dropna()
    j.columns = ["ff", "t10"]
    ax.fill_between(j.index, j.ff, j.t10, where=j.t10 < j.ff, color=C["ff"], alpha=.18, lw=0,
                    label="10-year below the policy rate (inverted)")
    ax.set_ylabel("Rate (%)")
    ax.set_ylim(0, 6.2)
    ax.legend(loc="upper left", frameon=False, fontsize=10.5)
    ax.set_title("② Interest rates", loc="left", fontsize=13.5, fontweight="bold")

    ax = axs[2]
    shade(ax)
    ax.plot(wk.index, wk.fed, color=C["fed"], lw=1.6, label=f"Fed total assets  ${wk.fed.iloc[-1]:.2f}T")
    ax.fill_between(wk.index, 0, wk.tga, color=C["tga"], alpha=.35, lw=0, label=f"Treasury General Account  ${wk.tga.iloc[-1]:.2f}T")
    ax.fill_between(wk.index, wk.tga, wk.tga + wk.rrp, color=C["rrp"], alpha=.35, lw=0, label=f"Reverse repo  ${wk.rrp.iloc[-1]:.2f}T")
    ax.plot(wk.index, wk.net, color=C["net"], lw=2, label=f"Net liquidity  ${wk.net.iloc[-1]:.2f}T")
    ax.set_ylabel("$ trillion")
    ax.set_ylim(0, 10)
    a3 = ax.twinx()
    a3.plot(m2.index, m2, color=C["m2"], lw=1.3, ls="--", label=f"M2 money supply (right)  ${m2.iloc[-1]:.1f}T")
    a3.set_ylabel("M2 ($ trillion)", color=C["m2"])
    a3.tick_params(axis="y", colors=C["m2"])
    a3.grid(False)
    a3.set_ylim(0, 25)
    h, h3 = ax.get_legend_handles_labels(), a3.get_legend_handles_labels()
    ax.legend(h[0] + h3[0], h[1] + h3[1], loc="upper left", frameon=False, fontsize=10, ncol=2)
    pk = wk.fed.idxmax()
    ax.annotate(f"peak ${wk.fed.max():.2f}T\n({pk:%b %Y})", (pk, wk.fed.max()), xytext=(12, -2), textcoords="offset points", fontsize=9.5)
    ax.set_title("③ Where the money sits: what the Fed created, minus what is parked at the Fed",
                 loc="left", fontsize=13.5, fontweight="bold")
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for a in axs:
        a.set_xlim(pd.Timestamp(START), pd.Timestamp(wk.index[-1]) + pd.Timedelta(days=60))
    fig.suptitle(f"SPY, QQQ, Interest Rates and Liquidity ({START[:4]}-{wk.index[-1].year})", fontsize=19, fontweight="bold", y=.94)
    fig.text(.125, .06, "Green shading = quantitative easing (QE); red = quantitative tightening (QT). Net liquidity = WALCL - WTREGEN - RRPONTSYD, weekly. "
             "M2 = M2SL, monthly.\nSources: FRED (Federal Reserve Bank of St. Louis), Yahoo Finance.", fontsize=9.5, color="#555")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)


def fig_assets(d, path):
    wk = d["wk"]
    fig, ax = plt.subplots(figsize=(14, 5.2))
    shade(ax, True)
    ax.stackplot(wk.index, wk.tsy, wk.mbs, wk.oth.clip(lower=0), colors=[C["tsy"], C["mbs"], C["oth"]], alpha=.75,
                 labels=[f"Treasury securities  ${wk.tsy.iloc[-1]:.2f}T", f"Mortgage-backed securities  ${wk.mbs.iloc[-1]:.2f}T",
                         f"Other (loans, gold, FX, ...)  ${wk.oth.iloc[-1]:.2f}T"])
    ax.set_ylabel("$ trillion")
    ax.legend(loc="upper left", frameon=False, fontsize=10.5)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(pd.Timestamp(START), pd.Timestamp(wk.index[-1]) + pd.Timedelta(days=60))
    ax.set_title("What the Fed owns: total assets by type", loc="left", fontsize=13.5, fontweight="bold", pad=18)
    fig.text(.125, -.02, "Sources: FRED series TREAST, WSHOMCB and WALCL (other = total - Treasuries - MBS).", fontsize=9.5, color="#555")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)


def T(v):
    return f"${v:.2f} trillion"


def page(d):
    wk, px, m2, ff, t10 = d["wk"], d["px"], d["m2"], d["ff"], d["t10"]
    idx = px / px.iloc[0] * 100
    lw, fed_pk = wk.iloc[-1], wk.fed.idxmax()
    rrp_pk, rrp_max = d["rrp"].idxmax(), d["rrp"].max()  # daily: the weekly series misses quarter-end spikes
    qt = wk["2022-04":"2025-12"]
    qt_lo = qt.fed.idxmin()
    m2y = (m2 / m2.shift(12) - 1)
    m2_pk_day = m2["2021":"2023"].idxmax()
    m2_lo_day = m2[m2_pk_day:"2024"].idxmin()
    at = lambda day: wk[wk.index >= pd.Timestamp(day)].iloc[0]  # first week on or after the day
    rows = [("Jan 2008, before the crisis", at(START)), (f"{fed_pk:%b %Y}, the peak", at(fed_pk)), (f"{lw.name:%b %Y}, latest", lw)]
    comp = "".join(f"<tr><th>{n}</th><td>{T(r.fed)}</td><td>{T(r.tsy)}</td><td>{T(r.mbs)}</td><td>{T(r.oth)}</td></tr>" for n, r in rows)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""---
layout: page
title: "Stocks, Rates and Liquidity"
permalink: /liquidity/
---
<!-- Written by _code/liquidity.py; do not edit by hand. Last run {stamp}. -->
<div class="lq" markdown="1">
<style>
.lq table {{ display: table !important; overflow: visible !important; width: auto !important; max-width: 100%;
  border-collapse: collapse; font-size: .85em; line-height: 1.35; box-shadow: none !important; margin: .4em 0 1.1em; }}
.lq th, .lq td {{ padding: .3em .6em; text-align: right; border: 0; box-shadow: none !important; }}
.lq tr:nth-child(odd) td, .lq tr:hover td {{ background: none; }}
.lq thead th {{ border-bottom: 1px solid rgba(128,128,128,.45); vertical-align: bottom; }}
.lq tbody tr + tr td, .lq tbody tr + tr th {{ border-top: 1px solid rgba(128,128,128,.15); }}
.lq tbody th, .lq thead th:first-child, .lq td.l {{ text-align: left; }}
.lq img {{ max-width: 100%; border: 1px solid rgba(128,128,128,.25); border-radius: 4px; }}
.lq .box {{ border-left: 4px solid #1f9e74; padding: .5em .9em; margin: .8em 0 1.2em; background: rgba(31,158,116,.06); }}
.lq .note {{ font-size: .78em; opacity: .75; }}
.lq .scroll {{ overflow-x: auto; }}
@media (max-width: 640px) {{ .lq table {{ font-size: .72em; }} .lq th, .lq td {{ padding: .25em .3em; }} }}
</style>

How have stock prices moved with interest rates and with the money the Federal Reserve puts into, and takes out of, the financial system? One chart, {START[:4]} to today, and what each line means.

<div class="box"><b>Latest:</b> policy rate <b>{ff.iloc[-1]:.2f}%</b> · 10-year Treasury yield <b>{t10.iloc[-1]:.2f}%</b> ({t10.index[-1]:%b %-d, %Y}) ·
Fed total assets <b>{T(lw.fed)}</b> (peak {T(wk.fed.max())}, {fed_pk:%b %Y}) · Treasury General Account <b>{T(lw.tga)}</b> ·
reverse repo <b>{T(lw.rrp)}</b> · net liquidity <b>{T(lw.net)}</b> ({lw.name:%b %-d, %Y}) · M2 <b>${m2.iloc[-1]:.1f} trillion</b> ({m2.index[-1]:%b %Y}).<br>
Since January {START[:4]}, SPY has grown {idx.SPY.iloc[-1] / 100:.1f}× and QQQ {idx.QQQ.iloc[-1] / 100:.1f}× (dividends reinvested).</div>

![SPY, QQQ, interest rates and liquidity](/assets/images/liquidity/liquidity.png)

## How to read the chart

All three panels share the same time axis. The shading marks what the Fed was doing with its balance sheet:
**green = quantitative easing (QE)**, when the Fed buys bonds and adds money to the system (QE1–QE3 in 2008–2014, and again in 2020–2022);
**red = quantitative tightening (QT)**, when it lets its bonds mature without replacing them and takes money out (2017–2019 and 2022–2025).

### ① Stocks and net liquidity

- **Blue (SPY) and purple (QQQ)** are prices with dividends reinvested, set to 100 in January {START[:4]} (left axis, log scale so equal percentage moves look the same size).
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
- Now the policy rate is down to {ff.iloc[-1]:.2f}% while the 10-year yield is {t10.iloc[-1]:.2f}%: short-term rates have come down but long-term rates have not followed, which weighs on stock valuations.

### ③ Where the money sits

- **Black is the Fed's total assets**: what it has bought (mostly bonds). Buying adds money to the system; letting bonds run off removes it.
- **The shaded areas at the bottom are money parked at the Fed**, not circulating: red is the Treasury General Account (the government's deposit account at the Fed), orange is the reverse repo facility (cash that money market funds and others lend the Fed overnight).
- **Green is net liquidity** = black − red − orange (the same line as in panel ①). **Dashed gray is M2**, all the money households and businesses hold (right axis).
- Fed assets grew from {T(at(START).fed)} in January {START[:4]} to {T(wk.fed.max())} in {fed_pk:%B %Y}, shrank under QT to {T(qt.fed.min())} in {qt_lo:%B %Y}, and are {T(lw.fed)} now.
- **The hidden cushion of 2022–2025:** the Fed's assets fell by about {T(wk.fed.max() - qt.fed.min())}, yet net liquidity barely moved, because about {T(rrp_max)} that had piled up in the reverse repo (daily peak {rrp_pk:%B %Y}) flowed back into the market and offset the tightening. The cushion is now used up: the reverse repo is at {T(lw.rrp)}.
- M2 fell in {m2_pk_day.year}–{m2_lo_day.year}, from ${m2[m2_pk_day]:.1f} to ${m2[m2_lo_day]:.1f} trillion, a rare decline, and is now at a record ${m2.iloc[-1]:.1f} trillion. In 2020–2021 it grew as much as {m2y.max():.0%} in a year.

**In one line:** from 2008 to 2022, "the Fed adds money, stocks rise; it takes money out, stocks fall" fit well. Since 2023, stocks have risen on earnings while liquidity stood still. Today short-term rates are falling while long-term rates rise, and the reverse-repo cushion that softened QT is gone.

## The terms

### M2: all the money people and businesses hold

Cash, checking and savings deposits, small time deposits and retail money market funds: money you can spend right away. Stocks, bonds and houses are not included, because they have to be sold first. M2 is **${m2.iloc[-1]:.1f} trillion**. Because a bank loan becomes someone else's deposit, M2 usually grows with the economy.

### Net liquidity: the Fed's money that is actually in the market

> **Net liquidity = Fed total assets − Treasury General Account − reverse repo**

| | Latest |
|---|---|
| Fed total assets: money the Fed has put in by buying bonds | {T(lw.fed)} |
| − Treasury General Account: taxes and bond proceeds the government keeps at the Fed | {T(lw.tga)} |
| − Reverse repo: cash parked at the Fed overnight | {T(lw.rrp)} |
| **= Net liquidity** | **{T(lw.net)}** |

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

<div class="scroll"><table><thead><tr><th></th><th>Total assets</th><th>Treasuries</th><th>MBS</th><th>Other</th></tr></thead><tbody>{comp}</tbody></table></div>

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

**What happened in 2021–2025:** after COVID QE and stimulus, cash was plentiful and bills were scarce, so the reverse repo swelled to {T(rrp_max)} ({rrp_pk:%B %Y}). Once the debt ceiling was resolved in June 2023, the Treasury issued a flood of bills paying more than the reverse repo, and the money moved out, through the government, back into the market, until the facility was nearly empty by 2025. That is how QT removed over $2 trillion from the Fed's balance sheet with little change in net liquidity.

<p class="note">Data: FRED (Federal Reserve Bank of St. Louis): WALCL, TREAST, WSHOMCB, WTREGEN, RRPONTSYD, M2SL, DFF, DGS10; Yahoo Finance for SPY and QQQ.
Prices and rates to {px.index[-1]:%b %-d, %Y}; Fed balance sheet to {lw.name:%b %-d, %Y}; M2 to {m2.index[-1]:%B %Y}.
Correlation is not causation, and this is an explanation of data, not investment advice.</p>

See also: [Market snapshot](/test/#market-snapshot) · [QQQ: Buying the Halvings](/halving-qqq/) · [TQQQ: Buying the Halvings](/halving-tqqq/)

</div>
"""


def main():
    d = load()
    IMG.mkdir(parents=True, exist_ok=True)
    fig_main(d, IMG / "liquidity.png")
    fig_assets(d, IMG / "fed-assets.png")
    (ROOT / "liquidity.md").write_text(page(d), encoding="utf-8")
    w = d["wk"].iloc[-1]
    print("as of", d["wk"].index[-1].date(), {k: round(float(v), 2) for k, v in w.items()})


if __name__ == "__main__":
    main()
