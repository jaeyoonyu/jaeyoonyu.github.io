"""Big U.S. IPOs since 2010, from the first confidential filing through the lock-ups and the first year of trading.
Writes ipos.md (/ipos/, linked from the Test page) and its figures in assets/images/ipos/.

Fifty large or well-known domestic companies that registered on Form S-1 (or S-11) and priced a traditional IPO
(no direct listings, SPACs or foreign F-1 filers). Chosen for size or name recognition, not a ranked list. For each, from SEC EDGAR (fetched at run time):
  - every registration filing: DRS / DRS/A (confidential drafts, made public later), S-1 and amendments, 424B4
  - the price range on the cover of each amendment, checked against the midpoint the same filing assumes in its
    body; the final price, base deal size, exchange and prospectus date from the 424B4
  - earnings-release dates (8-K, item 2.02), used for lock-ups that end around an earnings release
Lock-up terms are read by hand from each final prospectus into _code/ipo_lockups.json (with the source sentence).
Prices: Yahoo Finance via FinanceDataReader (split-adjusted closes); SPY for the market comparison.

Run from the repo root:  python _code/ipo_table.py
EDGAR asks automated clients to identify themselves; set SEC_USER_AGENT to "Name email" to use your own.
Downloaded filings are cached in IPO_CACHE (default ~/.cache/ipo_table).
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
CACHE = Path(os.environ.get("IPO_CACHE", Path.home() / ".cache" / "ipo_table"))
LOCKUPS = Path(__file__).resolve().parent / "ipo_lockups.json"
SHARES = Path(__file__).resolve().parent / "ipo_shares.json"  # share counts read from each final prospectus's "The Offering"
UA = {"User-Agent": os.environ.get("SEC_USER_AGENT", "Mozilla/5.0 (research script; contact: research@example.com)")}
# ticker: (name, SEC CIK)
IPOS = {
    "GM": ("General Motors", 1467858),
    "TSLA": ("Tesla", 1318605),
    "KMI": ("Kinder Morgan", 1506307),
    "HCA": ("HCA Healthcare", 860730),
    "GRPN": ("Groupon", 1490281),
    "META": ("Facebook (now Meta)", 1326801),
    "NOW": ("ServiceNow", 1373715),
    "PANW": ("Palo Alto Networks", 1327567),
    "WDAY": ("Workday", 1327811),
    "ZTS": ("Zoetis", 1555280),
    "HLT": ("Hilton", 1585689),
    "ALLY": ("Ally Financial", 40729),
    "SYF": ("Synchrony", 1601712),
    "CFG": ("Citizens Financial", 759944),
    "ETSY": ("Etsy", 1370637),
    "XYZ": ("Square (now Block)", 1512673),
    "SNAP": ("Snap", 1564408),
    "DBX": ("Dropbox", 1467623),
    "DOCU": ("DocuSign", 1261333),
    "MRNA": ("Moderna", 1682852),
    "LYFT": ("Lyft", 1759509),
    "PINS": ("Pinterest", 1506293),
    "ZM": ("Zoom", 1585521),
    "UBER": ("Uber", 1543151),
    "BYND": ("Beyond Meat", 1655210),
    "CRWD": ("CrowdStrike", 1535527),
    "PTON": ("Peloton", 1639825),
    "RKT": ("Rocket Companies", 1805284),
    "SNOW": ("Snowflake", 1640147),
    "U": ("Unity", 1810806),
    "ABNB": ("Airbnb", 1559720),
    "DASH": ("DoorDash", 1792789),
    "AFRM": ("Affirm", 1820953),
    "BMBL": ("Bumble", 1830043),
    "CPNG": ("Coupang", 1834584),
    "HOOD": ("Robinhood", 1783879),
    "RIVN": ("Rivian", 1874178),
    "CRBG": ("Corebridge Financial", 1889539),
    "CART": ("Instacart", 1579091),
    "ALAB": ("Astera Labs", 1736297),
    "RDDT": ("Reddit", 1713445),
    "RBRK": ("Rubrik", 1943896),
    "LINE": ("Lineage", 1868159),
    "CRWV": ("CoreWeave", 1769628),
    "CRCL": ("Circle", 1876042),
    "CHYM": ("Chime", 1795586),
    "FIG": ("Figma", 1579878),
    "CBRS": ("Cerebras", 2021728),
    "SPCX": ("SpaceX", 1181412),
    "ANT": ("Anthropic", 2130357),
}
# Corrections where the EDGAR text of a cover page disagrees with the rest of the same filing
_MID = "The range is not in the filing's EDGAR text (the cover shows blanks); the filing states the {m} midpoint, which matches the {r} range reported at the time."
OVERRIDES = {("SNOW", "2020-09-14"): ((100.0, 110.0),
             "The cover text in EDGAR still reads $75–$85, but the same amendment assumes a $105 midpoint and registers shares at up to $110: the range was raised to $100–$110."),
             ("ALAB", "2024-03-08"): ((27.0, 30.0), _MID.format(m="$28.50", r="$27–$30")),
             ("ALAB", "2024-03-18"): ((32.0, 34.0), _MID.format(m="$33.00", r="$32–$34")),
             ("RKT", "2020-07-28"): ((20.0, 22.0), _MID.format(m="$21.00", r="$20–$22"))}
# The first S-1 that belongs to the IPO, where an earlier S-1 was for something else (HCA's May 2009 S-1 registered debt)
PUB_FROM = {"HCA": "2010-05-01"}
FORMS = {"DRS", "DRS/A", "S-1", "S-1/A", "S-11", "S-11/A", "424B4", "424B1"}  # REITs (Lineage) register on S-11  # GM (2010) filed its final prospectus as a 424B1
DAYS_1Y = 252  # trading days in a year
N = r"(\d{1,4}(?:\.\d\d)?)"
RANGE = re.compile(r"(?:offering price|price per share)[^.]{0,120}?between \$\s?" + N + r" and \$\s?" + N, re.I)
MID = re.compile(r"assumed initial public offering price of \$\s?" + N + r" per share", re.I)
PRICE = re.compile(r"(?:initial )?public offering price (?:per share )?(?:of our common stock )?(?:is|of) \$\s?" + N, re.I)
SIZE = re.compile(r"([\d,]{7,}) Shares", re.I)
FIXED = re.compile(r"expect the initial public offering price to be \$\s?" + N + r" per share", re.I)  # SpaceX set one price, no range
COLORS = ["#2a78d4", "#8c5a2b", "#8a5cc9", "#0b7a75", "#1f9e74", "#e0567a", "#3b8ea5", "#e08a1e", "#d6532c", "#c79a00"]

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .22,
                     "font.size": 11, "axes.unicode_minus": False, "text.parse_math": False, "figure.facecolor": "white"})


def get(url, cache=True):
    f = CACHE / re.sub(r"[^\w.-]", "_", url.split("//", 1)[1])
    if cache and f.exists():
        return f.read_bytes()
    time.sleep(.15)  # EDGAR allows 10 requests a second
    b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
    if cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b)
    return b


def text(cik, acc, doc):
    raw = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}").decode("utf-8", "ignore")
    return re.sub(r"[\s\xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def submissions(cik):
    j = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", cache=False))
    return j, [j["filings"]["recent"]] + [json.loads(get("https://data.sec.gov/submissions/" + f["name"], cache=False)) for f in j["filings"].get("files", [])]


def filings(t, cik):
    j, blocks = submissions(cik)
    rows = [dict(form=b["form"][i], date=b["filingDate"][i], acc=b["accessionNumber"][i], doc=b["primaryDocument"][i])
            for b in blocks for i in range(len(b["form"])) if b["form"][i] in FORMS and b["filingDate"][i] >= PUB_FROM.get(t, "2009-01-01")]
    rows.sort(key=lambda r: (r["date"], r["form"]))
    pub = next(r for r in rows if r["form"] in ("S-1", "S-11"))
    # the IPO prospectus (not a later follow-on); GM filed two on the same day, one for preferred stock
    finals = [r for r in rows if r["form"].startswith("424B") and r["date"] > pub["date"]]
    finals = [r for r in finals if r["date"] == finals[0]["date"]]
    final = next((r for r in finals if "Preferred" not in text(cik, r["acc"], r["doc"])[:3000]), finals[0])
    rows = [r for r in rows if pub["date"] <= r["date"] <= final["date"] or (r["form"].startswith("DRS") and r["date"] < pub["date"])]
    rows = [r for r in rows if not r["form"].startswith("424B") or r is final]
    for r in rows:
        r["url"] = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['acc'].replace('-', '')}/{r['doc']}"
        if r["form"].startswith("DRS"):
            continue
        x = text(cik, r["acc"], r["doc"])
        if r is final:
            r["price"] = float(PRICE.search(x[:200000]).group(1))
            m = SIZE.search(x[:5000])
            r["units"] = int(m.group(1).replace(",", "")) if m else None
            m = (re.search(r"(New York Stock Exchange|NYSE|Nasdaq)[^.]{0,120}under the (?:ticker )?symbol", x, re.I)
                 or re.search(r"(New York Stock Exchange|NYSE|Nasdaq)", x[:20000], re.I))
            r["exch"] = ("Nasdaq" if m.group(1).lower() == "nasdaq" else "NYSE") if m else ""
            continue
        m = RANGE.search(x[:300000])
        r["range"] = (float(m.group(1)), float(m.group(2))) if m else None
        if not r["range"] and (m := FIXED.search(x[:300000])):
            r["range"], r["fixed"] = (float(m.group(1)), float(m.group(1))), True
        mids = {float(v) for v in MID.findall(x) if float(v) > 1}
        if (t, r["date"]) in OVERRIDES:
            r["range"], r["note"] = OVERRIDES[(t, r["date"])]
        elif r["range"] and mids and not any(abs(sum(r["range"]) / 2 - v) < .01 for v in mids):
            print(f"  check {t} {r['form']} {r['date']}: cover range {r['range']} vs assumed midpoint {sorted(mids)}")
    # earnings releases: 8-K with item 2.02, for lock-ups tied to an earnings release
    earn = sorted({b["filingDate"][i] for b in blocks for i in range(len(b["form"]))
                   if b["form"][i] in ("8-K", "6-K") and "2.02" in str(b.get("items", [""] * len(b["form"]))[i])})
    return rows, earn


_SPY = None


def spy():
    """SPY closes: the market for comparisons, and the trading calendar."""
    global _SPY
    if _SPY is None:
        _SPY = fdr.DataReader("SPY", "2010-01-01")["Close"].dropna()
    return _SPY


def tday(cal, day, after=0):
    """The first trading day on or after `day`, moved `after` trading days later."""
    k = cal.searchsorted(pd.Timestamp(day))
    k = min(k + after, len(cal) - 1) if k < len(cal) else None
    return cal[k] if k is not None and k < len(cal) else None


def release_date(rule, a, cal):
    """When one lock-up trigger frees the shares (first trading day they can be sold); None if not yet known."""
    if not rule:
        return None
    pdate, earn, c = a["pdate"], a["earn"], a["px_all"]["Close"]
    typ = rule.get("type")
    if typ == "days":
        # "during the period ending N days after the prospectus" -> free the day after day N;
        # "on (or after) the date that is N days after the prospectus" (on_day) -> free on day N itself
        n = int(rule["days"])
        free = pdate + pd.Timedelta(days=1 if n == 0 else n + (0 if rule.get("on_day") else 1))  # 0 = the first trading day
        return tday(cal, free) if free <= cal[-1] else ("future", free)
    if typ == "date":
        d = pd.Timestamp(rule["date"])
        return tday(cal, d) if d <= cal[-1] else ("future", d)
    if typ == "earnings":
        after = [pd.Timestamp(e) for e in earn if pd.Timestamp(e) > pdate]
        if rule.get("quarter_end"):
            after = [e for e in after if e > pd.Timestamp(rule["quarter_end"])]
        elif rule.get("nth"):
            after = after[int(rule["nth"]) - 1:]
        if not after:
            return ("pending", rule.get("quarter_end"))
        if rule.get("offset_calendar_days"):  # e.g. "the 13th day after the earnings release"
            d = tday(cal, after[0] + pd.Timedelta(days=int(rule["offset_calendar_days"])))
        else:
            d = tday(cal, after[0], int(rule.get("offset_trading_days") or 0))
        if d is None or d > cal[-1] or after[0] > cal[-1]:
            return ("pending", rule.get("quarter_end"))
        if rule.get("earliest_days"):
            floor = tday(cal, pdate + pd.Timedelta(days=int(rule["earliest_days"]) + 1))
            d = max(d, floor) if floor is not None else d
        return d
    if typ == "price":
        if rule.get("pct_above_ipo") is None:  # e.g. a market-cap test: not computed
            return ("test", None)
        lvl = a["price"] * (1 + float(rule["pct_above_ipo"]) / 100)
        start = str(rule.get("start_after") or "")
        m = re.search(r"(\d+)\s*(?:calendar )?days", start)
        if "earnings" in start.lower():
            after = [pd.Timestamp(e) for e in earn if pd.Timestamp(e) > pdate]
            if not after:
                return ("pending", None)
            s0 = after[0]
        elif m:
            s0 = pdate + pd.Timedelta(days=int(m.group(1)))
        else:
            s0 = pdate
        w, need = int(rule.get("window") or 1), int(rule.get("days_required") or 1)
        hit = (c >= lvl).astype(int).rolling(w).sum()
        ok = hit[(hit.index >= s0) & (hit >= need)]
        if not len(ok):
            return ("not met", None)
        return tday(cal, ok.index[0], int(rule.get("offset_trading_days") or 0) + 1)
    return None


def lockups(a, terms):
    cal = spy().index.union(a["px_all"].index)
    out = []
    for r in terms.get("releases", []):
        rules = r.get("alternatives") or []
        if r.get("combine") and rules:
            ds = [release_date(x, a, cal) for x in rules]
            real = [d for d in ds if isinstance(d, pd.Timestamp)]
            if r["combine"] == "earliest":
                d = min(real) if real else next((d for d in ds if d), None)
            else:
                d = max(real) if len(real) == len(ds) else next((d for d in ds if not isinstance(d, pd.Timestamp)), None)
        else:
            d = release_date(r.get("rule"), a, cal)
        x = dict(r, when=d if isinstance(d, pd.Timestamp) else None, status=None if isinstance(d, pd.Timestamp) else d)
        if x["when"] is not None:
            x["day_n"] = (x["when"] - a["day1"]).days
            x.update(reaction(a, x["when"]))
        out.append(x)
    # A price-tested early release that would only come after the main expiry never mattered: by then the shares were free anyway
    exp = [x["when"] for x in out if x["when"] is not None and re.search(r"expir|restricted period ends", x.get("label", ""), re.I)]
    if exp:
        for x in out:
            rules = [x.get("rule")] + (x.get("alternatives") or [])
            if x["when"] is not None and x["when"] > min(exp) and any(r and r.get("type") == "price" for r in rules):
                for k in ("when", "day_n", "r", "m", "x", "path", "spath"):
                    x.pop(k, None)
                x["when"], x["status"] = None, ("moot", None)
    out.sort(key=lambda x: (x["when"] is None, x["when"] or pd.Timestamp.max))
    return out


def reaction(a, day, k=5):
    """Return from k trading days before the release to k trading days after it, and the same for SPY."""
    c, s = a["px_all"]["Close"], spy()
    i = c.index.searchsorted(day)
    if i - k - 1 < 0 or i + k >= len(c):
        return {}
    r = float(c.iloc[i + k] / c.iloc[i - k - 1] - 1)
    m = float(s.asof(c.index[i + k]) / s.asof(c.index[i - k - 1]) - 1)
    path = (c.iloc[i - 10:i + 11] / c.iloc[i - 1]).values if i >= 10 and i + 11 <= len(c) else None
    spath = (s.reindex(c.index).ffill().iloc[i - 10:i + 11] / s.asof(c.index[i - 1])).values if path is not None else None
    return dict(r=r, m=m, x=r - m, path=path, spath=spath)


def unsplit(t, d):
    """Yahoo prices are adjusted for later stock splits; turn them back into the prices that traded at the time
    (so they compare with the IPO price). Price on day x = Yahoo price x product of the split ratios after x."""
    import yfinance as yf
    for attempt in range(4):  # Yahoo sometimes rate-limits; a silent failure would leave split stocks wrong
        try:
            sp = yf.Ticker(t).splits
            break
        except Exception as err:
            if attempt == 3:
                raise RuntimeError(f"could not read stock splits for {t}: {err}")
            time.sleep(5 * (attempt + 1))
    if sp is None or not len(sp):
        return d, []
    sp.index = sp.index.tz_localize(None).normalize()
    f = pd.Series(1.0, index=d.index)
    for day, ratio in sp.items():
        f[f.index < day] *= float(ratio)
    d = d.copy()
    for col in ("Open", "High", "Low", "Close"):
        if col in d:
            d[col] = d[col] * f
    return d, [(day, float(r)) for day, r in sp.items() if day > d.index[0]]


def analyze(t, rows, earn, terms, sh=None):
    name, cik = IPOS[t]
    final = next(r for r in rows if r["form"].startswith("424B"))
    p = final["price"]
    d = fdr.DataReader(t, (pd.Timestamp(final["date"]) - pd.Timedelta(days=10)).strftime("%Y-%m-%d"))
    d = d[d.index >= pd.Timestamp(final["date"]) - pd.Timedelta(days=6)]
    if "Volume" in d and (d["Volume"] > 0).any():  # drop stale pre-listing rows (Yahoo shows a flat price with no volume, e.g. Ally)
        d = d[d.index >= d.index[(d["Volume"] > 0).values.argmax()]]
    d, splits = unsplit(t, d)
    one = d.iloc[:DAYS_1Y + 1]
    c = one["Close"]
    uniq = []
    for dt, rg in [(r["date"], r["range"]) for r in rows if r.get("range")]:
        if not uniq or uniq[-1][1] != rg:
            uniq.append((dt, rg))
    drs = [r for r in rows if r["form"].startswith("DRS")]
    pub = next(r for r in rows if r["form"] in ("S-1", "S-11"))
    lo, hi = uniq[-1][1]
    fixed = lo == hi
    cal = spy().index.union(d.index)
    day1 = d.index[0]
    a = dict(
        t=t, name=name, cik=cik, exch=final.get("exch", ""), rows=rows, earn=earn, px=one, px_all=d, price=p, units=final.get("units"),
        size=p * final["units"] if final.get("units") else None,
        drs=drs[0]["date"] if drs else None, n_drs=len(drs), pub=pub["date"],
        conf_days=(pd.Timestamp(pub["date"]) - pd.Timestamp(drs[0]["date"])).days if drs else None,
        ranges=uniq, fixed=fixed,
        vs=("fixed price" if fixed else "above" if p > hi else "below" if p < lo else "top of range" if p == hi else "bottom of range" if p == lo else "within"),
        vs_first=p / (sum(uniq[0][1]) / 2) - 1,
        day1=day1, pdate=cal[cal.searchsorted(day1) - 1], close1=float(c.iloc[0]),
        full=len(c) > DAYS_1Y, end=c.index[-1], ret=float(c.iloc[-1]) / p - 1, hi=float(c.max()) / p - 1, hi_d=c.idxmax(),
        lo=float(c.min()) / p - 1, lo_d=c.idxmin(), below=float((c < p).mean()),
        first_below=(c[c < p].index[0] if (c < p).any() else None), n=len(c),
        lock_summary=terms.get("summary", ""), lock_notes=terms.get("notes", ""))
    sh = sh or {}
    if sh.get("shares_after"):
        new = sh.get("primary_shares") or 0
        pp = (sh.get("concurrent_private_placement_shares") or 0) if sh.get("private_placement_included_in_after") else 0
        a.update(cap_after=p * sh["shares_after"], cap_before=p * (sh["shares_after"] - new - pp),
                 primary=p * new, secondary=p * (sh.get("secondary_shares") or 0), pp=p * pp, shares_note=sh.get("notes", ""))
    a["locks"] = lockups(a, terms)
    a["main_lock"] = main_lock(a)
    return a


def main_lock(a):
    """The expiry that frees the bulk of the locked shares: the latest release within ~200 days of pricing,
    preferring ones labeled as an expiry (later items are usually side deals: private placements, founders, single holders).
    Returns (release, date, estimated) or None; estimated = the earnings date is not known yet, so the day-count cap is used."""
    cand = []
    for x in a["locks"]:
        d, est = x["when"], False
        if d is None and isinstance(x["status"], tuple) and x["status"][0] == "future":
            d = x["status"][1]
        if d is None:
            rules = [x.get("rule")] + (x.get("alternatives") or [])
            days = [r["days"] for r in rules if r and r.get("type") == "days"]
            if days and x.get("combine") != "latest":
                d, est = a["pdate"] + pd.Timedelta(days=min(days) + 1), True
        if d is not None and (d - a["pdate"]).days <= 200:
            cand.append((d, est, x))
    if not cand:
        return None
    pref = [c for c in cand if re.search(r"expir|restricted period ends", c[2].get("label", ""), re.I)] or cand
    d, est, x = max(pref, key=lambda c: c[0])
    return x, d, est


# ---------------------------------------------------------------- figures
def fig_ranges(A, path):
    fig, ax = plt.subplots(figsize=(13, 1.5 + .5 * len(A)))
    pts = [v / (sum(a["ranges"][0][1]) / 2) * 100 for a in A for v in (a["close1"], a["price"], *[x for _, r in a["ranges"] for x in r])]
    xlim = (min(pts) - 6, max(pts) + 48)  # room for the labels on the right
    min_len = (xlim[1] - xlim[0]) * .014  # shortest arrow drawn, so its head sits clearly past the diamond
    for k, a in enumerate(A):
        y = len(A) - 1 - k
        base = sum(a["ranges"][0][1]) / 2
        for j, (dt, (lo, hi)) in enumerate(a["ranges"]):
            off = (j - (len(a["ranges"]) - 1) / 2) * .22
            if lo == hi:
                ax.plot([lo / base * 100], [y + off], marker="|", ms=14, mew=3, color="#2a78d4", label="Fixed expected price")
            else:
                ax.plot([lo / base * 100, hi / base * 100], [y + off] * 2, color="#9bb7d9" if j == 0 else "#2a78d4", lw=6,
                        solid_capstyle="butt", label="First range" if j == 0 else "Revised range")
        x0, x1 = a["price"] / base * 100, a["close1"] / base * 100
        up = a["close1"] >= a["price"]
        col = "#1a7a5e" if up else "#c0392b"
        # IPO price (small diamond) -> first-day close (arrowhead). No shrink at either end, so even a 1% move
        # starts exactly at the IPO price and points the right way; the arrow is drawn over the diamond.
        ax.scatter(x0, y, marker="D", s=22, color="#111", zorder=4, label="IPO price")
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
    fig, ax = plt.subplots(figsize=(13, 7))
    full = [a for a in A if a["full"]]
    M = np.array([a["px"]["Close"].values[:DAYS_1Y + 1] / a["price"] for a in full])
    q1, med, q3 = np.percentile(M, 25, axis=0), np.median(M, axis=0), np.percentile(M, 75, axis=0)
    x = np.arange(M.shape[1])
    for a in A:
        c = a["px"]["Close"].values / a["price"]
        ax.plot(np.arange(len(c)), c, color="#b9c2cc", lw=.9, zorder=1)
    ax.fill_between(x, q1, q3, color="#2a78d4", alpha=.13, lw=0, label="Middle half (25th–75th percentile)", zorder=2)
    ax.plot(x, med, color="#111", lw=2.6, label=f"Median of the {len(full)} with a full year", zorder=3)
    ends = sorted(full, key=lambda a: a["ret"])
    show = ends[:3] + ends[-3:] + [a for a in A if not a["full"]]
    for k, a in enumerate(show):
        c = a["px"]["Close"].values / a["price"]
        col = COLORS[k % len(COLORS)]
        ax.plot(np.arange(len(c)), c, color=col, lw=1.7, zorder=4)
        ax.annotate(f"{a['name']} {a['ret']:+.0%}" + ("" if a["full"] else f" ({a['n']}d)"), (len(c) - 1, c[-1]),
                    xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=col, zorder=6,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=.85))
    ax.axhline(1, color="k", lw=1)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"×{v:g}"))
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    ax.set_yticks([.2, .3, .5, .7, 1, 1.5, 2, 3, 5])
    ax.set_xlim(0, DAYS_1Y + 75)
    ax.set_xticks([0, 21, 63, 126, 189, 252])
    ax.set_xticklabels(["Day 1", "1 mo", "3 mo", "6 mo", "9 mo", "1 yr"])
    ax.legend(loc="upper left", frameon=False, fontsize=10)
    ax.set_title("The first year: closing price ÷ IPO price (log scale; gray = each IPO, the best and worst three labeled)",
                 loc="left", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_each(A, path):
    cols = 5 if len(A) > 24 else 4
    rows = int(np.ceil(len(A) / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(3.3 * cols, 2.5 * rows), squeeze=False)
    for k, a in enumerate(A):
        ax = axs[k // cols][k % cols]
        c = a["px"]["Close"]
        lo, hi = a["ranges"][-1][1]
        if hi > lo:
            ax.axhspan(lo, hi, color="#2a78d4", alpha=.12, lw=0)
        ax.axhline(a["price"], color="k", lw=1)
        ax.fill_between(c.index, c, a["price"], where=c >= a["price"], color="#1f9e74", alpha=.15, lw=0)
        ax.fill_between(c.index, c, a["price"], where=c < a["price"], color="#d6532c", alpha=.15, lw=0)
        ax.plot(c.index, c, color="#333", lw=1.1, marker="o" if len(c) < 30 else None, ms=2.5)
        for x in a["locks"]:
            if x["when"] is not None and x["when"] <= c.index[-1]:
                ax.axvline(x["when"], color="#e08a1e", lw=1.2, ls="--")
        span = f"{a['n']} days" if not a["full"] else "1 yr"
        ax.set_title(f"{a['name']}: ${a['price']:g} IPO, {span} {a['ret']:+.0%}", loc="left", fontsize=9.5, fontweight="bold")
        ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
        ax.tick_params(labelsize=8)
        if len(c) < 60:
            ax.xaxis.set_major_locator(mdates.AutoDateLocator(maxticks=4))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
        else:
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    for j in range(len(A), rows * cols):
        axs[j // cols][j % cols].axis("off")
    fig.text(.01, .003, "Black line = IPO price; blue band = final price range; green / red = above / below the IPO price; "
             "orange dashes = lock-up releases.", fontsize=9.5, color="#555")
    fig.tight_layout(rect=(0, .012, 1, 1))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_lockup(A, path):
    # one event per company: its final expiry (the last release with prices on both sides), so staged schedules don't count many times
    ev = [(a, a["main_lock"][0]) for a in A if a["main_lock"] and a["main_lock"][0].get("path") is not None]
    fig, ax = plt.subplots(figsize=(13, 5.6))
    xs = np.arange(-10, 11)
    rel = []
    for a, x in ev:
        y = x["path"] / x["spath"]  # vs SPY
        rel.append(y)
        ax.plot(xs, (y - 1) * 100, color="#c9d1da", lw=.9)
    R = np.array(rel)
    ax.plot(xs, (np.median(R, axis=0) - 1) * 100, color="#d6532c", lw=2.6, label=f"Median of {len(R)} companies' main lock-up expiries")
    ax.plot(xs, (R.mean(axis=0) - 1) * 100, color="#111", lw=1.6, ls="--", label="Mean")
    ax.axvline(0, color="#e08a1e", lw=1.4, ls="--")
    ax.text(0.3, ax.get_ylim()[1] * .9 if ax.get_ylim()[1] > 0 else 1, "first day the shares are free", color="#e08a1e", fontsize=9.5)
    ax.axhline(0, color="k", lw=.8)
    ax.set_xticks(xs[::2])
    ax.set_xlabel("Trading days from the lock-up release")
    ax.set_ylabel("Return vs SPY since the day before (%)")
    ax.set_ylim(max(-40, ax.get_ylim()[0]), min(40, ax.get_ylim()[1]))
    ax.legend(loc="lower left", frameon=False)
    ax.set_title("Around lock-up releases: the stock vs SPY, 10 trading days either side", loc="left", fontsize=13.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- page
def P(v, d=0):
    return f"{v * 100:+.{d}f}%".replace("-", "−")


def D(s):
    return pd.Timestamp(s).strftime("%b %-d, %Y")


def money(v):
    return f"${v / 1e9:,.1f}B" if v >= 1e9 else f"${v / 1e6:,.0f}M"


def rng(r):
    return f"${r[0]:g} (fixed)" if r[0] == r[1] else f"${r[0]:g}–${r[1]:g}"


def esc(s):
    return html.escape(str(s or ""), quote=True)


def lock_cell(x):
    if x["when"] is not None:
        return f'{D(x["when"])}<small>day {x["day_n"]}</small>'
    st = x["status"]
    if isinstance(st, tuple):
        if st[0] == "moot":
            return "price test not met before the expiry<small>did not apply</small>"
        if st[0] == "test":
            return "if a market-value test is met<small>not computed</small>"
        if st[0] == "future":
            return f'{D(st[1])}<small>scheduled</small>'
        if st[0] == "pending":
            return "after an earnings release<small>not yet</small>"
        if st[0] == "not met":
            return "price test not met<small>so far</small>"
    return "—"


def next_release(a):
    """The next lock-up release after the last close, in words."""
    fut = [x["status"][1] for x in a["locks"] if isinstance(x["status"], tuple) and x["status"][0] == "future"]
    fut += [x["when"] for x in a["locks"] if x["when"] is not None and x["when"] > a["end"]]
    if fut:
        return f"next lock-up release {D(min(fut))}"
    if any(isinstance(x["status"], tuple) and x["status"][0] == "pending" for x in a["locks"]):
        return "next lock-up release after its next earnings report"
    return "all lock-ups released"


def page(A):
    rows = []
    for a in A:
        rg = "<br>".join(f'{rng(r)} <span class="d">{pd.Timestamp(dt):%b %-d}</span>' for dt, r in a["ranges"])
        vs = {"above": "up", "below": "dn"}.get(a["vs"], "")
        d1 = a["close1"] / a["price"] - 1
        rows.append(
            f'<tr><th>{a["name"]}<small>{a["t"]} · {a["exch"]}</small></th>'
            + (f'<td>{D(a["drs"])}<br>→ {D(a["pub"])}<small>{a["n_drs"]} draft{"s" if a["n_drs"] > 1 else ""} · {a["conf_days"]} days</small></td>'
               if a["drs"] else f'<td>—<br>→ {D(a["pub"])}<small>public from the start</small></td>')
            + f'<td>{rg}</td><td><b>${a["price"]:g}</b><small class="{vs}">{a["vs"]}</small><small>{P(a["vs_first"])} vs 1st mid</small></td>'
            + (f'<td>{money(a["cap_before"])} → <b>{money(a["cap_after"])}</b><small>{"new " + money(a["primary"]) if a["primary"] else "no new shares"}'
               + (f' · sold {money(a["secondary"])}' if a["secondary"] else "") + (f' · private {money(a["pp"])}' if a["pp"] else "")
               + f'</small><small>new = {a["primary"] / a["cap_after"]:.1%} of cap</small></td>' if a.get("cap_after") else "<td>—</td>")
            + f'<td class="{"up" if d1 >= 0 else "dn"}">{P(d1)}<small>{D(a["day1"])}</small><small>${a["price"]:g} → ${a["close1"]:.2f}</small></td>'
            f'<td class="{"up" if a["ret"] >= 0 else "dn"}">{P(a["ret"])}<small>{"1 yr" if a["full"] else str(a["n"]) + " days"}</small>'
            f'<small>best <span class="up">{P(a["hi"])}</span> worst <span class="dn">{P(a["lo"])}</span></small>'
            f'<small>below IPO on {a["below"]:.0%} of days</small></td></tr>')
    table = ('<div class="scroll"><table><thead><tr><th>Company<small>ticker · exchange</small></th>'
             "<th>Filing<small>first DRS → public S-1</small></th><th>Price range(s)<small>date filed</small></th>"
             "<th>IPO price<small>vs final range</small></th><th>Market cap at IPO price<small>before → after the IPO</small><small>new shares · sold by holders</small></th>"
             "<th>Day one<small>IPO price → close</small></th><th>First year<small>close vs IPO price</small></th></tr></thead><tbody>"
             + "".join(rows) + "</tbody></table></div>")

    # lock-ups: one row per company (first release, the final expiry, reaction around it); every release in the details below
    lrows, ldetails = [], []
    for a in A:
        L = a["locks"]
        if not L:
            continue
        dated = [x for x in L if x["when"] is not None]
        first = dated[0] if dated else None
        ml = a["main_lock"]
        final = ml[0] if ml else L[-1]
        if ml and ml[2]:
            free = f'by {D(ml[1])}<small>earlier if the earnings release comes first</small>'
        else:
            free = lock_cell(final)
        react = (f'<td class="{"up" if final["x"] >= 0 else "dn"}">{P(final["x"], 1)}<small>stock {P(final["r"], 1)}</small></td>'
                 if "r" in final else "<td>—</td>")
        lrows.append(f'<tr><th>{a["name"]}</th><td>{len(L)}</td>'
                     f'<td>{lock_cell(first) if first else "—"}</td><td class="l">{esc(final.get("label"))}</td>'
                     f'<td>{free}</td>{react}</tr>')
        items = []
        for x in L:
            pct = f' · {x["share_pct"]:g}%' if isinstance(x.get("share_pct"), (int, float)) else ""
            rx = f' · stock {P(x["r"], 1)}, vs SPY {P(x["x"], 1)}' if "r" in x else ""
            items.append(f'<li>{lock_cell(x).replace("<small>", " <small>(").replace("</small>", ")</small>")} — <b>{esc(x.get("label"))}</b>'
                         f' <small>{esc(x.get("who"))}{pct}{rx}</small>'
                         + (f'<br><small>{esc(x["condition"])}</small>' if x.get("condition") else "")
                         + f'<br><small>“{esc(x.get("quote"))}”</small></li>')
        ldetails.append(f'<details><summary><b>{a["name"]}</b>: {esc(a["lock_summary"])}</summary><ul>{"".join(items)}</ul>'
                        + (f'<p class="note">Assumptions: {esc(a["lock_notes"])}</p>' if a["lock_notes"] else "") + "</details>")
    ltable = ('<div class="scroll"><table class="lk"><thead><tr><th>Company</th><th>Releases</th><th>First release<small>day after first trade</small></th>'
              '<th class="l">Main expiry<small>when most locked shares are free</small></th><th>Free to sell</th><th>vs SPY<small>−5 → +5 days</small></th></tr></thead><tbody>'
              + "".join(lrows) + "</tbody></table></div>")

    details = []
    for a in A:
        items = []
        for r in a["rows"]:
            extra = ""
            if r.get("range"):
                extra = f" — {'fixed expected price' if r.get('fixed') else 'range'} {rng(r['range'])}"
            if r.get("price"):
                extra = f" — priced at ${r['price']:g}" + (f", {r['units']:,} shares" if r.get("units") else "")
            note = f" <small>({r['note']})</small>" if r.get("note") else ""
            items.append(f"<li>{D(r['date'])} · <a href=\"{r['url']}\">{r['form']}</a>{extra}{note}</li>")
        details.append(f"<details><summary><b>{a['name']}</b>: {len(a['rows'])} filings, {D(a['rows'][0]['date'])} – {D(a['rows'][-1]['date'])}</summary><ul>{''.join(items)}</ul></details>")

    done = [a for a in A if a["full"]]
    above = [a for a in A if a["vs"] == "above"]
    top = [a for a in A if a["vs"] == "top of range"]
    rest = [a for a in A if a["vs"] not in ("above", "top of range")]
    pops = sorted(A, key=lambda a: a["close1"] / a["price"])
    under = sorted([a for a in done if a["ret"] < 0], key=lambda a: a["ret"])
    conf = [a["conf_days"] for a in A if a["conf_days"] is not None]
    longest = max((a for a in A if a["conf_days"] is not None), key=lambda a: a["conf_days"])
    pre = [a for a in A if a["conf_days"] is None]
    ev = [x for a in A for x in a["locks"] if "x" in x]
    main = [a["main_lock"][0] for a in A if a["main_lock"] and "x" in a["main_lock"][0]]
    fmt_vs = lambda a: {"below": "below the range", "within": "within the range", "bottom of range": "at the bottom",
                        "fixed price": "a fixed price"}.get(a["vs"], a["vs"])
    bullets = [
        f"**Confidential first.** {len(conf)} of {len(A)} filed confidential drafts (DRS) before the public S-1, a median of {int(np.median(conf))} days earlier "
        f"({longest['name']}'s drafts ran for {longest['conf_days']} days). The {len(pre)} that filed in public from the start "
        f"({', '.join(a['name'] for a in pre)}) all date from 2010–2014: confidential filing began with the JOBS Act in April 2012 "
        f"and, until July 2017, was open only to emerging growth companies (under $1 billion of revenue).",
        f"**Demand moved the price up.** {len(above)} of {len(A)} priced above their final range and {len(top)} at its top; "
        f"{len([a for a in A if len(a['ranges']) > 1])} raised the range before pricing. The rest — "
        + "; ".join(f"{lab}: {', '.join(a['name'] for a in rest if fmt_vs(a) == lab)}"
                    for lab in dict.fromkeys(fmt_vs(a) for a in rest)) + ".",
        f"**Day one is not the verdict.** First-day moves ran from {P(pops[0]['close1'] / pops[0]['price'] - 1)} ({pops[0]['name']}) to "
        f"{P(pops[-1]['close1'] / pops[-1]['price'] - 1)} ({pops[-1]['name']}); the median was {P(float(np.median([a['close1'] / a['price'] - 1 for a in A])))}.",
        f"**The first year split them.** Of the {len(done)} with a full year of trading, {len(under)} ended it below the IPO price "
        f"(worst: {', '.join(a['name'] + ' ' + P(a['ret']) for a in under[:5])}); the median ended at {P(float(np.median([a['ret'] for a in done])))}, "
        f"and the best were {', '.join(a['name'] + ' ' + P(a['ret']) for a in sorted(done, key=lambda a: -a['ret'])[:3])}.",
    ]
    if ev:
        neg = sum(x["x"] < 0 for x in ev)
        bullets.append(
            f"**Lock-ups: more stages than the classic 180 days.** {sum(len(a['locks']) > 1 for a in A)} of {len(A)} had more than one release "
            f"(early releases after an earnings report or a price test, or several tranches). Around the {len(ev)} releases with price data, "
            f"the stock lagged SPY in {neg} (median {P(float(np.median([x['x'] for x in ev])), 1)} from 5 trading days before to 5 after); "
            f"around each company's main expiry ({len(main)} companies), the median was {P(float(np.median([x['x'] for x in main])), 1)}, and the stock lagged SPY in {sum(x['x'] < 0 for x in main)} of them.")
    lock_line = (f"{sum(len(a['locks']) > 1 for a in A)} of {len(A)} set more than one release; around each company's main expiry "
                 f"({len(main)} with prices on both sides) the stock's median return was {P(float(np.median([x['x'] for x in main])), 1)} vs SPY "
                 f"from 5 trading days before to 5 after, and it lagged SPY in {sum(x['x'] < 0 for x in main)} of them.") if main else ""
    late = [a for a in A if not a["full"]]
    if late:
        bullets.append("**Still in year one:** " + "; ".join(
            f"{a['name']} ({a['n']} trading days, {P(a['ret'])} vs ${a['price']:g}" +
            (", " + next_release(a) if a["locks"] else "") + ")"
            for a in late) + ".")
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
.ip tbody th, .ip thead th:first-child, .ip .l {{ text-align: left; }}
.ip table.lk td.l {{ white-space: normal; min-width: 10em; max-width: 13em; }}
.ip table.lk {{ font-size: .7em; }}
.ip details li {{ margin-bottom: .45em; }}
.ip small {{ display: block; font-size: .85em; opacity: .7; font-weight: 400; }}
.ip .d {{ font-size: .85em; opacity: .7; }}
.ip .up {{ color: #1a7a5e; }} .ip .dn {{ color: #c0392b; }}
.ip .scroll {{ overflow-x: auto; }}
.ip img {{ max-width: 100%; border: 1px solid rgba(128,128,128,.25); border-radius: 4px; }}
.ip details {{ margin: .3em 0; font-size: .9em; }}
.ip details.big {{ font-size: 1em; border: 1px solid rgba(128,128,128,.3); border-radius: 6px; padding: .5em .5em; margin: .6em 0 1.2em; }}
.ip details.big > summary {{ cursor: pointer; font-weight: 600; }} .ip details ul {{ margin: .3em 0 .6em; }} .ip details li small {{ display: inline; }}
.ip .note {{ font-size: .78em; opacity: .75; }}
</style>

{len(A)} large or well-known U.S. IPOs since 2010 by U.S. companies (registered on Form S-1, or S-11 for a REIT; priced through underwriters; no direct listings, SPACs or foreign F-1 filers),
chosen for deal size or name recognition rather than as a ranked list:
when each company first filed, how its price range moved, where it priced, when insiders could start selling, and what the stock did in its first year.

## Key findings

{chr(10).join('- ' + b for b in bullets)}

## The table

{table}
<p class="note">Dates are EDGAR filing dates. A DRS is a draft registration statement submitted confidentially; the SEC releases it publicly later, under its original date.
Price ranges are from the cover of each S-1/A; "vs 1st mid" compares the IPO price with the midpoint of the first range. SpaceX gave a single expected price instead of a range.
Market cap = IPO price × all classes of common stock outstanding before / right after the IPO (basic shares, from "The Offering" in the final prospectus; options and unvested RSUs not counted).
New = shares the company sold (primary); sold = shares existing holders sold (secondary); both before the underwriters' option. Prices are daily closes from Yahoo Finance, turned back into the prices that traded at the time where a stock later split (e.g. Tesla, Palo Alto Networks, Hilton);
"first year" = close 252 trading days after the first trading day, or the latest close.</p>

## From price range to first-day close

![Price ranges, IPO price and first-day close](/assets/images/ipos/ranges.png)

## The first year

![First-year price paths relative to the IPO price](/assets/images/ipos/paths.png)

![Each IPO's first year](/assets/images/ipos/each.png)

## Lock-up expirations

{lock_line}

<details class="big"><summary>Show the lock-up table, the chart and every release</summary>

<p>Before an IPO, insiders and existing investors agree not to sell for a period, typically 180 days. Many recent deals release shares in stages instead:
early after an earnings report, early if the stock trades well above the IPO price, or in tranches. Each release below is the first trading day the shares can be sold,
computed from the terms in the final prospectus (and, for earnings-linked releases, the date of the earnings 8-K).</p>

{ltable}
<p class="note">One row per company: how many separate releases its prospectus sets, the first one, and the main expiry (the latest release within about 200 days of the IPO, which frees the bulk of the locked shares;
later items such as private-placement or founder lock-ups are in the list below), with the stock's return
from the close 5 trading days before that day to the close 5 trading days after, and the same minus SPY's return.
Price tests (e.g. "closes at least 25% above the IPO price for 10 of 15 trading days") are checked against daily closes; where the filing leaves room for interpretation, the note under each company says what was assumed.
Holders may also have been released early by the underwriters, which is not always disclosed.</p>

<img src="/assets/images/ipos/lockups.png" alt="Returns around lock-up releases">

<h3>The lock-up terms, quoted from each final prospectus</h3>

{chr(10).join(ldetails)}

</details>

## Every filing, with links to EDGAR

{chr(10).join(details)}

<p class="note">Sources: SEC EDGAR (registration statements, final prospectuses, earnings 8-Ks); Yahoo Finance (prices). Data as of {max(a['end'] for a in A):%B %-d, %Y}.
A look back at {len(A)} deals, not investment advice.</p>

See also: [Market snapshot](/test/#market-snapshot) · [Stocks, Rates and Liquidity](/liquidity/)

</div>
"""


def main():
    terms = json.loads(LOCKUPS.read_text()) if LOCKUPS.exists() else {}
    shares = json.loads(SHARES.read_text()) if SHARES.exists() else {}
    A = []
    for t, (name, cik) in IPOS.items():
        print(t, name)
        rows, earn = filings(t, cik)
        A.append(analyze(t, rows, earn, terms.get(t, {}), shares.get(t)))
    A.sort(key=lambda a: a["day1"])
    IMG.mkdir(parents=True, exist_ok=True)
    fig_ranges(A, IMG / "ranges.png")
    fig_paths(A, IMG / "paths.png")
    fig_each(A, IMG / "each.png")
    if any(x.get("path") is not None for a in A for x in a["locks"]):
        fig_lockup(A, IMG / "lockups.png")
    (ROOT / "ipos.md").write_text(page(A), encoding="utf-8")
    for a in A:
        print(f"{a['t']:5} {a['vs']:15} day1 {a['close1'] / a['price'] - 1:+.1%} 1y {a['ret']:+.1%} locks "
              + "; ".join(f"{x.get('label')}: {x['when'].date() if x['when'] is not None else x['status']}"
                          + (f" ({x['x']:+.1%} vs SPY)" if 'x' in x else '') for x in a["locks"]))


if __name__ == "__main__":
    main()
