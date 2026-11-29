"""Big IPOs since 2010, from the first confidential filing to the first year of trading.
Writes ipos.md (/ipos/, linked from the Test page) and its figures in assets/images/ipos/.

For each company, from SEC EDGAR (fetched at run time):
  - every registration filing: DRS / DRS/A (confidential drafts, made public later), S-1 or F-1 and amendments, 424B4 (final prospectus)
  - the price range on the cover of each amendment ("between $X and $Y per share"), checked against the midpoint
    the same filing assumes in its body; the final price and base deal size from the 424B4
From Yahoo Finance via FinanceDataReader: daily prices for the first year of trading.

Run from the repo root:  python _code/ipo_table.py
EDGAR asks automated clients to identify themselves; set SEC_USER_AGENT to "Name email" to use your own.
"""
import html
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import FinanceDataReader as fdr
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "images" / "ipos"
UA = {"User-Agent": os.environ.get("SEC_USER_AGENT", "Mozilla/5.0 (research script; contact: research@example.com)")}
# ticker: (name, CIK, exchange, unit sold)
IPOS = {
    "META": ("Facebook (now Meta)", 1326801, "Nasdaq", "share"),
    "BABA": ("Alibaba", 1577552, "NYSE", "ADS"),
    "LYFT": ("Lyft", 1759509, "Nasdaq", "share"),
    "UBER": ("Uber", 1543151, "NYSE", "share"),
    "SNOW": ("Snowflake", 1640147, "NYSE", "share"),
    "ABNB": ("Airbnb", 1559720, "Nasdaq", "share"),
    "RIVN": ("Rivian", 1874178, "Nasdaq", "share"),
    "ARM": ("Arm Holdings", 1973239, "Nasdaq", "ADS"),
    "RDDT": ("Reddit", 1713445, "NYSE", "share"),
    "ANT": ("Anthropic", 2130357, "Nasdaq", "share"),
}
# Corrections where the EDGAR text of a cover page disagrees with the rest of the same filing
OVERRIDES = {("SNOW", "2020-09-14"): ((100.0, 110.0),
             "The cover text in EDGAR still reads $75–$85, but the same amendment assumes a $105 midpoint and registers shares at up to $110: the range was raised to $100–$110.")}
FORMS = {"DRS", "DRS/A", "S-1", "S-1/A", "F-1", "F-1/A", "424B4"}
DAYS_1Y = 252  # trading days in a year
N = r"(\d{1,4}(?:\.\d\d)?)"
RANGE = re.compile(r"(?:offering price|price per (?:share|ADS))[^.]{0,120}?between (?:US)?\$\s?" + N + r" and (?:US)?\$\s?" + N, re.I)
MID = re.compile(r"assumed initial public offering price of (?:US)?\$\s?" + N + r" per (?:share|ADS)", re.I)
PRICE = re.compile(r"(?:initial )?public offering price (?:per (?:share|ADS) )?(?:of the ADSs )?(?:is|of) (?:US)?\$\s?" + N, re.I)
SIZE = re.compile(r"([\d,]{7,}) (?:Shares|American Depositary Shares|ADSs)", re.I)
COLORS = ["#2a78d4", "#8c5a2b", "#8a5cc9", "#111111", "#1f9e74", "#e0567a", "#3b8ea5", "#e08a1e", "#d6532c", "#c79a00"]

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .22,
                     "font.size": 11, "axes.unicode_minus": False, "text.parse_math": False, "figure.facecolor": "white"})


def get(url):
    time.sleep(.15)  # EDGAR allows 10 requests a second
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def text(cik, acc, doc):
    raw = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}").decode("utf-8", "ignore")
    return re.sub(r"[\s\xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def filings(t, cik):
    j = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    blocks = [j["filings"]["recent"]] + [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"].get("files", [])]
    rows = [dict(form=b["form"][i], date=b["filingDate"][i], acc=b["accessionNumber"][i], doc=b["primaryDocument"][i])
            for b in blocks for i in range(len(b["form"])) if b["form"][i] in FORMS]
    rows.sort(key=lambda r: (r["date"], r["form"]))
    final = next(r for r in rows if r["form"] == "424B4")
    pub = next(r for r in rows if r["form"] in ("S-1", "F-1"))
    rows = [r for r in rows if r["date"] <= final["date"] and not (r["form"].startswith("DRS") and r["date"] > pub["date"])]
    for r in rows:
        r["url"] = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['acc'].replace('-', '')}/{r['doc']}"
        if r["form"].startswith("DRS"):
            continue
        x = text(cik, r["acc"], r["doc"])
        if r["form"] == "424B4":
            r["price"] = float(PRICE.search(x[:200000]).group(1))
            m = SIZE.search(x[:5000])
            r["units"] = int(m.group(1).replace(",", "")) if m else None
            continue
        m = RANGE.search(x[:300000])
        r["range"] = (float(m.group(1)), float(m.group(2))) if m else None
        mids = {float(v) for v in MID.findall(x) if float(v) > 1}
        if (t, r["date"]) in OVERRIDES:
            r["range"], r["note"] = OVERRIDES[(t, r["date"])]
        elif r["range"] and mids and not any(abs(sum(r["range"]) / 2 - v) < .01 for v in mids):
            print(f"  check {t} {r['form']} {r['date']}: cover range {r['range']} vs assumed midpoint {sorted(mids)}")
    return rows


def analyze(t, rows):
    name, cik, exch, unit = IPOS[t]
    final = next(r for r in rows if r["form"] == "424B4")
    p = final["price"]
    d = fdr.DataReader(t, (pd.Timestamp(final["date"]) - pd.Timedelta(days=10)).strftime("%Y-%m-%d"))
    d = d[d.index >= pd.Timestamp(final["date"]) - pd.Timedelta(days=6)].iloc[:DAYS_1Y + 1]
    c = d["Close"]
    ranges = [(r["date"], r["range"]) for r in rows if r.get("range")]
    uniq = []
    for dt, rg in ranges:
        if not uniq or uniq[-1][1] != rg:
            uniq.append((dt, rg))
    drs = [r for r in rows if r["form"].startswith("DRS")]
    pub = next(r for r in rows if r["form"] in ("S-1", "F-1"))
    lo, hi = uniq[-1][1]
    first_mid = sum(uniq[0][1]) / 2
    full = len(c) > DAYS_1Y
    return dict(
        t=t, name=name, cik=cik, exch=exch, unit=unit, rows=rows, px=d, price=p, units=final.get("units"),
        size=p * final["units"] if final.get("units") else None,
        drs=drs[0]["date"] if drs else None, n_drs=len(drs), pub=pub["date"], pub_form=pub["form"],
        conf_days=(pd.Timestamp(pub["date"]) - pd.Timestamp(drs[0]["date"])).days if drs else None,
        ranges=uniq, vs=("above" if p > hi else "below" if p < lo else "top of range" if p == hi else "bottom of range" if p == lo else "within"),
        vs_first=p / first_mid - 1,
        day1=d.index[0], close1=float(c.iloc[0]),
        full=full, end=c.index[-1], ret=float(c.iloc[-1]) / p - 1, hi=float(c.max()) / p - 1, hi_d=c.idxmax(),
        lo=float(c.min()) / p - 1, lo_d=c.idxmin(), below=float((c < p).mean()),
        first_below=(c[c < p].index[0] if (c < p).any() else None), n=len(c))


# ---------------------------------------------------------------- figures
def fig_ranges(A, path):
    fig, ax = plt.subplots(figsize=(13, 6.4))
    pts = [v / (sum(a["ranges"][0][1]) / 2) * 100 for a in A for v in (a["close1"], a["price"], *[x for _, r in a["ranges"] for x in r])]
    xlim = (min(pts) - 6, max(pts) + 48)  # room for the labels on the right
    min_len = (xlim[1] - xlim[0]) * .014  # shortest arrow drawn, so its head sits clearly past the diamond
    for k, a in enumerate(A):
        y = len(A) - 1 - k
        base = sum(a["ranges"][0][1]) / 2
        for j, (dt, (lo, hi)) in enumerate(a["ranges"]):
            off = (j - (len(a["ranges"]) - 1) / 2) * .22
            ax.plot([lo / base * 100, hi / base * 100], [y + off] * 2, color="#9bb7d9" if j == 0 else "#2a78d4", lw=6,
                    solid_capstyle="butt", label=("First range" if j == 0 else "Revised range") if k == 0 or (j and not any(len(b["ranges"]) > 1 for b in A[:k])) else None)
        x0, x1 = a["price"] / base * 100, a["close1"] / base * 100
        up = a["close1"] >= a["price"]
        col = "#1a7a5e" if up else "#c0392b"
        # IPO price (small diamond) -> first-day close (arrowhead). No shrink at either end, so even a 1% move
        # starts exactly at the IPO price and points the right way; the arrow is drawn over the diamond.
        ax.scatter(x0, y, marker="D", s=22, color="#111", zorder=4, label="IPO price" if k == 0 else None)
        x1v = x1 if abs(x1 - x0) >= min_len else x0 + (min_len if up else -min_len)
        ax.annotate("", xy=(x1v, y), xytext=(x0, y), zorder=5,
                    arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.28", color=col, lw=1.8, shrinkA=0, shrinkB=0))
        ax.text(max(x1v, x0, max(r[1] for _, r in a["ranges"]) / base * 100) + 4, y,
                f"${a['price']:g} → ${a['close1']:.2f}  ({(a['close1'] / a['price'] - 1):+.0%})", va="center", fontsize=9.5, color=col)
    ax.set_xlim(*xlim)
    ax.set_ylim(-.7, len(A) - .3)
    ax.set_yticks(range(len(A)))
    ax.set_yticklabels([f"{a['name']} ({a['day1']:%b %Y})" for a in A][::-1])
    ax.axvline(100, color="#999", lw=.8, ls="--")
    ax.set_xlabel("Price, as % of the midpoint of the first price range")
    ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.plot([], [], color="#555", lw=2, marker=">", markevery=[1], label="IPO price → first-day close")
    h, lab = ax.get_legend_handles_labels()
    keep = {}
    for hh, ll in zip(h, lab):
        keep.setdefault(ll, hh)
    ax.legend(keep.values(), keep.keys(), loc="upper right", frameon=True, framealpha=.95, fontsize=9.5)
    ax.set_title("From price range to IPO price to first-day close", loc="left", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_paths(A, path):
    fig, ax = plt.subplots(figsize=(13, 6.6))
    for k, a in enumerate(A):
        c = a["px"]["Close"] / a["price"]
        ax.plot(np.arange(len(c)), c.values, color=COLORS[k % len(COLORS)], lw=2.6 if a["t"] == "ANT" else 1.4,
                label=f"{a['name']}  {a['ret']:+.0%}" + ("" if a["full"] else f" ({a['n']} days)"))
        ax.scatter(len(c) - 1, c.values[-1], color=COLORS[k % len(COLORS)], s=18, zorder=5)
    ax.axhline(1, color="k", lw=1)
    ax.text(DAYS_1Y + 2, 1, " IPO price", va="center", fontsize=9.5)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"×{v:g}"))
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    ax.set_yticks([.3, .5, .7, 1, 1.5, 2, 3, 4])
    ax.set_xlim(0, DAYS_1Y + 30)
    ax.set_xticks([0, 21, 63, 126, 189, 252])
    ax.set_xticklabels(["Day 1", "1 mo", "3 mo", "6 mo", "9 mo", "1 yr"])
    ax.legend(loc="upper left", frameon=False, fontsize=9.5, ncol=2, title="Close vs IPO price after one year", title_fontsize=9.5)
    ax.set_title("The first year: closing price ÷ IPO price (log scale)", loc="left", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_each(A, path):
    cols = 2
    rows = int(np.ceil(len(A) / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(13, 2.9 * rows), squeeze=False)
    for k, a in enumerate(A):
        ax = axs[k // cols][k % cols]
        c = a["px"]["Close"]
        lo, hi = a["ranges"][-1][1]
        ax.axhspan(lo, hi, color="#2a78d4", alpha=.12, lw=0)
        ax.axhline(a["price"], color="k", lw=1)
        ax.fill_between(c.index, c, a["price"], where=c >= a["price"], color="#1f9e74", alpha=.15, lw=0)
        ax.fill_between(c.index, c, a["price"], where=c < a["price"], color="#d6532c", alpha=.15, lw=0)
        ax.plot(c.index, c, color=COLORS[k % len(COLORS)], lw=1.3, marker="o" if len(c) < 30 else None, ms=3)
        ax.set_title(f"{a['name']} ({a['t']}): IPO ${a['price']:g}, {'1 yr' if a['full'] else f'{a['n']} days'} {a['ret']:+.0%}",
                     loc="left", fontsize=10.5, fontweight="bold")
        ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
        if len(c) < 30:
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
        else:
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    for j in range(len(A), rows * cols):
        axs[j // cols][j % cols].axis("off")
    fig.text(.01, .003, "Black line = IPO price; blue band = final price range; green / red = above / below the IPO price.", fontsize=9.5, color="#555")
    fig.tight_layout(rect=(0, .015, 1, 1))
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- page
def P(v, d=0):
    return f"{v * 100:+.{d}f}%".replace("-", "−")


def D(s):
    return pd.Timestamp(s).strftime("%b %-d, %Y")


def money(v):
    return f"${v / 1e9:,.1f}B" if v >= 1e9 else f"${v / 1e6:,.0f}M"


def rng(r, unit):
    return f"${r[0]:g}–${r[1]:g}"


def page(A):
    rows = []
    for a in A:
        # one line per range, with the date it was filed ("small" spans stay inline here)
        rg = "<br>".join(f'{rng(r, a["unit"])} <span class="d">{pd.Timestamp(dt):%b %-d}</span>' for dt, r in a["ranges"])
        vs = {"above": "up", "below": "dn"}.get(a["vs"], "")
        d1 = a["close1"] / a["price"] - 1
        rows.append(
            f'<tr><th>{a["name"]}<small>{a["t"]} · {a["exch"]}' + (" · ADS" if a["unit"] == "ADS" else "")
            + (f' · {money(a["size"])}' if a["size"] else "") + "</small></th>"
            f'<td>{D(a["drs"]) if a["drs"] else "—"}' + (f'<small>{a["n_drs"]} drafts</small>' if a["n_drs"] > 1 else "") + "</td>"
            f'<td>{D(a["pub"])}<small>{a["pub_form"]}' + (f' · {a["conf_days"]} days later' if a["conf_days"] is not None else "") + "</small></td>"
            f'<td>{rg}</td><td><b>${a["price"]:g}</b><small class="{vs}">{a["vs"]}</small><small>{P(a["vs_first"])} vs 1st mid</small></td>'
            f'<td class="{"up" if d1 >= 0 else "dn"}">{P(d1)}<small>{D(a["day1"])}</small><small>${a["price"]:g} → ${a["close1"]:.2f}</small></td>'
            f'<td class="{"up" if a["ret"] >= 0 else "dn"}">{P(a["ret"])}<small>{"1 yr" if a["full"] else str(a["n"]) + " days"}</small>'
            f'<small>best <span class="up">{P(a["hi"])}</span> worst <span class="dn">{P(a["lo"])}</span></small></td>'
            f'<td>{a["below"]:.0%}<small>{("from " + a["first_below"].strftime("%b %-d, %Y")) if a["first_below"] is not None else "never"}</small></td></tr>')
    table = ('<div class="scroll"><table><thead><tr><th>Company<small>ticker · exchange · base deal</small></th>'
             "<th>First confidential<br>draft (DRS)</th><th>Public<br>S-1 / F-1</th><th>Price range(s)<small>date filed</small></th>"
             "<th>IPO price<small>vs final range</small></th><th>Day one<small>IPO price → close</small></th>"
             "<th>First year<small>close vs IPO price</small></th><th>Days closed<br>below IPO</th></tr></thead><tbody>"
             + "".join(rows) + "</tbody></table></div>")
    details = []
    for a in A:
        items = []
        for r in a["rows"]:
            extra = ""
            if r.get("range"):
                extra = f" — range {rng(r['range'], a['unit'])}"
            if r.get("price"):
                extra = f" — priced at ${r['price']:g}" + (f", {r['units']:,} {'ADSs' if a['unit'] == 'ADS' else 'shares'}" if r.get("units") else "")
            note = f" <small>({r['note']})</small>" if r.get("note") else ""
            items.append(f"<li>{D(r['date'])} · <a href=\"{r['url']}\">{r['form']}</a>{extra}{note}</li>")
        details.append(f"<details><summary><b>{a['name']}</b>: {len(a['rows'])} filings, {D(a['rows'][0]['date'])} – {D(a['rows'][-1]['date'])}</summary><ul>{''.join(items)}</ul></details>")
    done = [a for a in A if a["full"]]
    above = [a for a in A if a["vs"] == "above"]
    pops = sorted(A, key=lambda a: a["close1"] / a["price"])
    under = [a for a in done if a["ret"] < 0]
    ever_below = [a for a in done if a["first_below"] is not None]
    conf = [a["conf_days"] for a in A if a["conf_days"] is not None]
    ant = next((a for a in A if a["t"] == "ANT"), None)
    bullets = [
        f"**Confidential first.** {len(conf)} of {len(A)} filed confidential drafts (DRS) before their public registration statement, a median of {int(np.median(conf))} days earlier "
        f"(Reddit's drafts ran for {max(conf)} days). For {' and '.join(a['name'] for a in A if a['conf_days'] is None)}, no draft appears on EDGAR before the public filing"
        + (" — Facebook filed in February 2012, two months before the JOBS Act opened confidential filing to most IPO companies" if any(a["t"] == "META" for a in A) else "") + ".",
        f"**Demand moved the price up.** {len(above)} of {len(A)} priced above their final range "
        f"({', '.join(a['name'] for a in above)}) and {sum(a['vs'] == 'top of range' for a in A)} at its top "
        f"({', '.join(a['name'] for a in A if a['vs'] == 'top of range')}); {len([a for a in A if len(a['ranges']) > 1])} raised the range before pricing. "
        f"The biggest step-up from the first range midpoint was {max(A, key=lambda a: a['vs_first'])['name']} ({P(max(a['vs_first'] for a in A))})"
        + "".join(f"; {a['name']} priced {'at the bottom of' if a['vs'] == 'bottom of range' else 'within' if a['vs'] == 'within' else 'below'} its range" for a in A if a["vs"] in ("within", "bottom of range", "below")) + ".",
        f"**Day one is not the verdict.** First-day moves ran from {P(pops[0]['close1'] / pops[0]['price'] - 1)} ({pops[0]['name']}) to {P(pops[-1]['close1'] / pops[-1]['price'] - 1)} ({pops[-1]['name']}).",
        f"**The first year split them.** Of the {len(done)} with a full year of trading, {len(under)} ended it below the IPO price "
        f"({', '.join(f'{a['name']} {P(a['ret'])}' for a in under)}) and {len(ever_below)} closed below the IPO price at some point.",
    ]
    if ant:
        bullets.append(f"**Anthropic** is {ant['n']} trading days in: priced at ${ant['price']:g} (range {rng(ant['ranges'][-1][1], 'share')}), "
                       f"closed day one at ${ant['close1']:.2f} ({P(ant['close1'] / ant['price'] - 1)}), and is {P(ant['ret'])} vs the IPO price as of {ant['end']:%b %-d}. "
                       f"At {money(ant['size'])} before the underwriters' option, it is by far the largest offering here.")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""---
layout: page
title: "Big IPOs: from Confidential Filing to the First Year"
permalink: /ipos/
---
<!-- Written by _code/ipo_table.py; do not edit by hand. Last run {stamp}. -->
<div class="ip" markdown="1">
<style>
.ip table {{ display: table !important; overflow: visible !important; width: auto !important; max-width: none;
  border-collapse: collapse; font-size: .74em; line-height: 1.3; box-shadow: none !important; margin: .4em 0 1em; }}
.ip th, .ip td {{ padding: .35em .36em; text-align: right; white-space: nowrap; border: 0; box-shadow: none !important; vertical-align: top; }}
.ip tr:nth-child(odd) td, .ip tr:hover td {{ background: none; }}
.ip thead th {{ border-bottom: 1px solid rgba(128,128,128,.45); vertical-align: bottom; }}
.ip tbody tr + tr td, .ip tbody tr + tr th {{ border-top: 1px solid rgba(128,128,128,.15); }}
.ip tbody th, .ip thead th:first-child {{ text-align: left; }}
.ip small {{ display: block; font-size: .85em; opacity: .7; font-weight: 400; }}
.ip .d {{ font-size: .85em; opacity: .7; }}
.ip .up {{ color: #1a7a5e; }} .ip .dn {{ color: #c0392b; }}
.ip .scroll {{ overflow-x: auto; }}
.ip img {{ max-width: 100%; border: 1px solid rgba(128,128,128,.25); border-radius: 4px; }}
.ip details {{ margin: .3em 0; font-size: .9em; }} .ip details ul {{ margin: .3em 0 .6em; }} .ip details small {{ display: inline; }}
.ip .note {{ font-size: .78em; opacity: .75; }}
</style>

Ten of the largest U.S.-listed IPOs since 2010: when each company first filed (confidentially, then publicly), how its price range moved, where it priced, and what the stock did in its first year.

## Key findings

{chr(10).join('- ' + b for b in bullets)}

## The table

{table}
<p class="note">Dates are EDGAR filing dates. A DRS is a draft registration statement submitted confidentially; the SEC releases it publicly later, under its original date.
Price ranges are from the cover of each S-1/A or F-1/A (initial ranges usually appear a week or two before pricing); "vs 1st mid" compares the IPO price with the midpoint of the first range.
Base deal = IPO price × shares (or ADSs) offered, before the underwriters' option. Prices are daily closes from Yahoo Finance, adjusted for later splits; "after 1 year" = close 252 trading days after the first trading day, or the latest close.
Alibaba and Arm sold American depositary shares (ADSs).</p>

## From price range to first-day close

![Price ranges, IPO price and first-day close](/assets/images/ipos/ranges.png)

## The first year

![First-year price paths relative to the IPO price](/assets/images/ipos/paths.png)

![Each IPO's first year](/assets/images/ipos/each.png)

## Every filing, with links to EDGAR

{chr(10).join(details)}

<p class="note">Sources: SEC EDGAR (registration filings, final prospectuses); Yahoo Finance (prices). Data as of {max(a['end'] for a in A):%B %-d, %Y}.
A look back at ten deals, not investment advice.</p>

See also: [Market snapshot](/test/#market-snapshot) · [Stocks, Rates and Liquidity](/liquidity/)

</div>
"""


def main():
    A = []
    for t, (name, cik, _, _) in IPOS.items():
        print(t, name)
        A.append(analyze(t, filings(t, cik)))
    A.sort(key=lambda a: a["day1"])
    IMG.mkdir(parents=True, exist_ok=True)
    fig_ranges(A, IMG / "ranges.png")
    fig_paths(A, IMG / "paths.png")
    fig_each(A, IMG / "each.png")
    (ROOT / "ipos.md").write_text(page(A), encoding="utf-8")
    for a in A:
        print(f"{a['t']:5} DRS {a['drs']} pub {a['pub']} ranges {[r for _, r in a['ranges']]} price {a['price']} {a['vs']} "
              f"size {money(a['size']) if a['size'] else '-'} day1 {a['close1'] / a['price'] - 1:+.1%} 1y {a['ret']:+.1%} below {a['below']:.0%}")


if __name__ == "__main__":
    main()
