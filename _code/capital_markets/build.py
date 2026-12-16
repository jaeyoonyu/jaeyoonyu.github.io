"""Build capital-markets/index.html: a standalone page for ACC250 / ACC531 built from SEC EDGAR.

Run from the repo root:  python _code/capital_markets/build.py [--update | --refresh | --offline]
Built and committed by .github/workflows/capital-markets.yml (secret SEC_USER_AGENT).

Data (all from SEC EDGAR, fetched at build time, cached in _code/capital_markets/cache/):
  * submissions API  (data.sec.gov/submissions/CIK##########.json): company profile and the list of
    10-K / 10-Q filings (period end = reportDate, filed = filingDate)
  * companyfacts API (data.sec.gov/api/xbrl/companyfacts/CIK##########.json): XBRL facts. Each
    fiscal year's numbers are taken from that year's own 10-K (as originally reported).
  * Yahoo Finance chart API (query1.finance.yahoo.com): weekly closing prices for 5 years
    (adjusted for splits, not for dividends) and stock split events.
  * each 10-K's FilingSummary.xml and R files (www.sec.gov/Archives/edgar/data/...): the face
    financial statements as the SEC renders them from the XBRL, see statements.py.

The SEC requires automated clients to identify themselves and throttles those that do not. Set
SEC_USER_AGENT to "Your Name you@example.edu" before a run that fetches; files already in the cache
are not fetched again. --refresh ignores the cache.

The data is embedded in the page, so the page is one file that works offline.
"""
import json
import re
import os
import sys
import time
import urllib.request

import segments as SG
import statements as ST
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CACHE = HERE / 'cache'
OUT = ROOT / 'capital-markets' / 'index.html'
TEMPLATE = HERE / 'template.html'

# Ticker and the short name used in labels. Order = order on the page. CIKs are looked up in the
# SEC's ticker file (www.sec.gov/files/company_tickers.json).
COMPANIES = [
    ('WMT', 'Walmart'),
    ('COST', 'Costco'),
    ('ORCL', 'Oracle'),
    ('UAL', 'United Airlines'),
    ('PZZA', "Papa John's"),
    ('DPZ', "Domino's"),
    ('DECK', 'Deckers'),
    ('CROX', 'Crocs'),
    ('NKE', 'Nike'),
]
YEARS = 3  # most recent fiscal years (10-Ks) to show

UA = os.environ.get('SEC_USER_AGENT', 'edu-course-tool research@example.com')
REFRESH = '--refresh' in sys.argv  # fetch everything again
UPDATE = '--update' in sys.argv    # fetch again what changes over time (filing lists, XBRL facts,
                                   # prices); a filing's own files never change and stay cached
OFFLINE = '--offline' in sys.argv  # cached files only; what is not cached is left out
ARCHIVE_REFUSED = False  # www.sec.gov refused this contact (it wants an email); its files are left out


def fetch(url, name, live=False):
    """Bytes of an SEC URL, cached under cache/<name>. Refuses the SEC's rate-limit page.
    live: the file changes over time, so --update fetches it again."""
    global ARCHIVE_REFUSED
    path = CACHE / name
    if path.exists() and not REFRESH and not (live and UPDATE):
        return path.read_bytes()
    if OFFLINE or (ARCHIVE_REFUSED and url.startswith('https://www.sec.gov/')):
        raise FileNotFoundError(name)
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 403 and url.startswith('https://www.sec.gov/'):
            # data.sec.gov (filing lists, XBRL facts) takes a name-only contact; www.sec.gov
            # (filing documents: statements, segments) wants an email. Build what data.sec.gov gives.
            ARCHIVE_REFUSED = True
            print(f'www.sec.gov refused {url} (HTTP 403): add an email to SEC_USER_AGENT to fetch '
                  'filing documents. Statements and segments not cached are left out.')
            raise FileNotFoundError(name)
        if e.code in (403, 429):
            sys.exit(f'SEC refused {url} (HTTP {e.code}). Set SEC_USER_AGENT to your name and email, '
                     'wait 10 minutes and run again (files fetched so far stay cached).')
        raise
    time.sleep(1)  # SEC fair access: stay far under its 10 requests a second
    if b'Request Rate Threshold Exceeded' in data[:2000]:
        sys.exit(f'SEC rate limit reached at {url}; wait 10 minutes and run again (cached files are kept).')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def fetch_json(url, name, live=False):
    return json.loads(fetch(url, name, live))


D = date.fromisoformat


def fy_label(end):
    """Fiscal year named for the calendar year in which most of it falls: the year it ends, except
    for a 52/53-week year that runs a few days into January (Domino's fiscal 2022 ended Jan 1, 2023)."""
    end = D(end) if isinstance(end, str) else end
    return end.year - 1 if end.month == 1 and end.day <= 7 else end.year


KNOWN_CIK = {'WMT': 104169, 'COST': 909832, 'ORCL': 1341439, 'UAL': 100517, 'PZZA': 901491,
             'DPZ': 1286681, 'DECK': 910521, 'CROX': 1334036, 'NKE': 320187}


def cik_of(ticker):
    try:
        table = fetch_json('https://www.sec.gov/files/company_tickers.json', 'company_tickers.json', live=True)
    except FileNotFoundError:
        return KNOWN_CIK.get(ticker)
    return next((r['cik_str'] for r in table.values() if r['ticker'] == ticker), None)

# ---------------------------------------------------------------------------------------------
# Key financials. Each metric tries its concepts in order and takes the first one the 10-K tagged.
# kind: 'dur' = flow over the fiscal year, 'inst' = balance at fiscal year end.
METRICS = [
    # key, label, statement group, kind, unit, concepts
    ('revenue', 'Total revenues', 'Income statement', 'dur', 'USD',
     ['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'SalesRevenueNet']),
    ('opinc', 'Operating income', 'Income statement', 'dur', 'USD', ['OperatingIncomeLoss']),
    ('ni', 'Net income attributable to {name}', 'Income statement', 'dur', 'USD', ['NetIncomeLoss']),
    ('eps', 'Diluted earnings per share', 'Income statement', 'dur', 'USD/shares',
     ['EarningsPerShareDiluted']),
    ('assets', 'Total assets', 'Balance sheet', 'inst', 'USD', ['Assets']),
    ('liab', 'Total liabilities', 'Balance sheet', 'inst', 'USD', ['Liabilities']),
    ('equity', 'Total equity', 'Balance sheet', 'inst', 'USD',
     ['StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest', 'StockholdersEquity']),
    ('cfo', 'Net cash from operating activities', 'Cash flows', 'dur', 'USD',
     ['NetCashProvidedByUsedInOperatingActivities']),
    ('capex', 'Capital expenditures', 'Cash flows', 'dur', 'USD',
     ['PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets']),
]
TEMP_EQUITY = ['RedeemableNoncontrollingInterestEquityCarryingAmount',
               'TemporaryEquityCarryingAmountIncludingPortionAttributableToNoncontrollingInterests',
               'TemporaryEquityCarryingAmountAttributableToParent']


def fact(gaap, concept, unit, accn, end, kind):
    """The value a filing (accn) reported for the fiscal year ending `end`, or None."""
    for x in gaap.get(concept, {}).get('units', {}).get(unit, []):
        if x['accn'] != accn or x['end'] != end:
            continue
        if kind == 'inst' and 'start' not in x:
            return x['val']
        if kind == 'dur' and 'start' in x and (D(end) - D(x['start'])).days > 340:
            return x['val']
    return None


def key_financials(facts, tenks, name):
    gaap = facts['facts']['us-gaap']
    rows = []
    for key, label, group, kind, unit, concepts in METRICS:
        row = {'key': key, 'label': label.format(name=name), 'group': group, 'unit': unit,
               'values': [], 'concepts': [], 'computed': [False] * len(tenks)}
        for k in tenks:
            val = con = None
            for c in concepts:
                val = fact(gaap, c, unit, k['accn'], k['end'], kind)
                if val is not None:
                    con = 'us-gaap:' + c
                    break
            row['values'].append(val)
            row['concepts'].append(con)
        rows.append(row)
    # Total liabilities: many companies show no total line. Then: total liabilities and equity
    # - total equity - temporary (mezzanine) equity such as redeemable noncontrolling interest.
    by = {r['key']: r for r in rows}
    liab, eq = by['liab'], by['equity']
    for i, k in enumerate(tenks):
        if liab['values'][i] is not None:
            continue
        lse = fact(gaap, 'LiabilitiesAndStockholdersEquity', 'USD', k['accn'], k['end'], 'inst')
        if lse is None or eq['values'][i] is None:
            continue
        temp = sum(fact(gaap, c, 'USD', k['accn'], k['end'], 'inst') or 0 for c in TEMP_EQUITY)
        liab['values'][i] = lse - eq['values'][i] - temp
        liab['computed'][i] = True
        liab['concepts'][i] = ('Computed: us-gaap:LiabilitiesAndStockholdersEquity − total equity'
                               + (' − temporary equity' if temp else ''))
        liab.setdefault('temp', [0] * len(tenks))[i] = temp
    return rows


def dei_latest(facts, concept, accn):
    for unit in facts['facts'].get('dei', {}).get(concept, {}).get('units', {}).values():
        for x in unit:
            if x['accn'] == accn:
                return {'val': x['val'], 'asof': x['end']}
    return None


# ---------------------------------------------------------------------------------------------
# Fiscal calendar: quarter ends and year ends from the 10-Q / 10-K period ends.

def filings(sub, forms):
    r = sub['filings']['recent']
    out = []
    for i, f in enumerate(r['form']):
        if f in forms and r['reportDate'][i]:
            out.append({'form': f, 'end': r['reportDate'][i], 'filed': r['filingDate'][i],
                        'accn': r['accessionNumber'][i], 'doc': r['primaryDocument'][i]})
    return out


def next_year(d, weekly):
    """Same point one fiscal year later: +52 weeks for 52/53-week filers, else the same month-end."""
    if weekly:
        return d + timedelta(days=364)
    if (d + timedelta(days=1)).month != d.month:  # a month-end stays a month-end (Feb 28/29)
        first_after = date(d.year + 1 + (d.month == 12), d.month % 12 + 1, 1)
        return first_after - timedelta(days=1)
    return date(d.year + 1, d.month, d.day)


def fiscal_calendar(sub, cik, today):
    docs = filings(sub, {'10-K', '10-Q'})
    tenks = sorted([f for f in docs if f['form'] == '10-K'], key=lambda f: f['end'], reverse=True)
    ends = [D(f['end']) for f in tenks]
    lengths = [(a - b).days for a, b in zip(ends, ends[1:])][:6]
    weekly = all(n % 7 == 0 for n in lengths)  # 52/53-week fiscal year

    def link(f):
        acc = f['accn'].replace('-', '')
        return f'https://www.sec.gov/ix?doc=/Archives/edgar/data/{cik}/{acc}/{f["doc"]}'

    def year(fy_end, prev_end):
        qs = sorted([f for f in docs if f['form'] == '10-Q' and prev_end < D(f['end']) < fy_end],
                    key=lambda f: f['end'])
        k = next((f for f in tenks if D(f['end']) == fy_end), None)
        rows = [dict(f, expected=False, url=link(f)) for f in qs]
        rows.append(dict(k, expected=False, url=link(k)) if k else
                    {'form': '10-K', 'end': fy_end.isoformat(), 'expected': True})
        return rows

    # latest completed fiscal year and the one in progress
    done_end, prev_end = ends[0], ends[1]
    done = year(done_end, prev_end)
    cur_end = next_year(done_end, weekly)
    cur = year(cur_end, done_end)
    # fill quarters not yet reported, one fiscal year after the same quarter last year
    reported = {r['end'] for r in cur if not r['expected']}
    if len(cur) < 4:
        tail = cur[-1]
        filed_q = [r for r in cur if r['form'] == '10-Q']
        for q in done[len(filed_q):3]:
            e = next_year(D(q['end']), weekly).isoformat()
            if e not in reported:
                filed_q.append({'form': '10-Q', 'end': e, 'expected': True})
        cur = filed_q + [tail]

    def label(rows, start):
        prev = start
        for i, r in enumerate(rows):
            r['q'] = f'Q{i + 1}'
            r['start'] = (prev + timedelta(days=1)).isoformat()
            r['days'] = (D(r['end']) - prev).days
            if r.get('filed'):
                r['lag'] = (D(r['filed']) - D(r['end'])).days
            prev = D(r['end'])
        return rows

    def fy(rows, start, end):
        return {'fy': fy_label(end), 'start': (start + timedelta(days=1)).isoformat(),
                'end': end.isoformat(), 'days': (end - start).days,
                'complete': not rows[-1]['expected'], 'quarters': label(rows, start)}

    return {'weekly': weekly, 'years': [fy(done, prev_end, done_end), fy(cur, done_end, cur_end)],
            'pastYearEnds': [e.isoformat() for e in ends[:PRICE_YEARS + 3]],
            'tenks': tenks[:YEARS], 'link': link}


def fye_text(cal):
    """Plain description of the fiscal year end."""
    end = D(cal['years'][0]['end'])
    if cal['weekly']:
        day = end.strftime('%A')
        return f'52/53-week year ending on a {day} near the end of {end.strftime("%B")}'
    return end.strftime('%B ') + str(end.day)


# ---------------------------------------------------------------------------------------------
# Stock price (Yahoo Finance) and shares outstanding (10-K / 10-Q cover pages)

PRICE_YEARS = 5


def prices(ticker):
    path = CACHE / 'prices' / f'{ticker}.json'
    if REFRESH or UPDATE or not path.exists():
        if OFFLINE:
            return None
        url = (f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}'
               f'?range={PRICE_YEARS}y&interval=1wk&events=split')
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (course page builder)'})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    res = json.loads(path.read_text())['chart']['result'][0]
    closes = res['indicators']['quote'][0]['close']
    pts = [[date.fromtimestamp(t).isoformat(), round(c, 2)] for t, c in zip(res['timestamp'], closes) if c is not None]
    splits = [{'date': date.fromtimestamp(v['date']).isoformat(), 'ratio': v['numerator'] / v['denominator'],
               'text': v['splitRatio']} for v in (res.get('events') or {}).get('splits', {}).values()]
    return {'source': 'Yahoo Finance', 'weekly': pts, 'splits': sorted(splits, key=lambda x: x['date'])}


def shares_history(facts, since):
    """Shares outstanding as stated on each 10-K / 10-Q cover page (dei), oldest first."""
    seen, out = set(), []
    for unit in facts['facts'].get('dei', {}).get('EntityCommonStockSharesOutstanding', {}).get('units', {}).values():
        for x in sorted(unit, key=lambda x: (x['end'], x['filed'])):
            if x['form'] not in ('10-K', '10-Q') or x['end'] < since or x['end'] in seen:
                continue
            seen.add(x['end'])
            out.append({'asof': x['end'], 'val': x['val'], 'form': x['form'], 'filed': x['filed']})
    if len(out) >= 4:
        return out, 'cover'
    # Companies with two share classes (Nike: class A and B) tag the cover-page count by class, and
    # companyfacts keeps no per-class facts. Fall back to each quarter's weighted-average basic shares.
    seen, wavg = set(), []
    g = facts['facts'].get('us-gaap', {})
    for x in sorted(g.get('WeightedAverageNumberOfSharesOutstandingBasic', {}).get('units', {}).get('shares', []),
                    key=lambda x: (x['end'], x['filed'])):
        days = (D(x['end']) - D(x['start'])).days
        if x['form'] not in ('10-K', '10-Q') or not 80 <= days <= 100 or x['end'] < since or x['end'] in seen:
            continue
        seen.add(x['end'])
        wavg.append({'asof': x['end'], 'val': x['val'], 'form': x['form'], 'filed': x['filed']})
    return (wavg, 'wavg') if len(wavg) > len(out) else (out, 'cover')


# ---------------------------------------------------------------------------------------------
# Major filings: periodic reports, amendments, proxy statements, and 8-Ks on results, guidance
# (Regulation FD) and restatements, from the start of the oldest fiscal year shown to today.

PERIODIC = {'10-K': 'Annual report', '10-Q': 'Quarterly report',
            '10-K/A': 'Amended annual report', '10-Q/A': 'Amended quarterly report',
            'DEF 14A': 'Proxy statement'}
ITEMS_8K = {'2.02': 'Results of operations (earnings release)',
            '4.02': 'Non-reliance on previously issued financial statements (restatement)',
            '7.01': 'Regulation FD disclosure (outlook, investor presentations)'}


def all_filings(sub, cik, since):
    """The submissions 'recent' block, plus older pages when it does not reach back to `since`."""
    blocks = [sub['filings']['recent']]
    for f in sub['filings'].get('files', []):
        if min(blocks[0]['filingDate']) <= since:
            break
        if f['filingTo'] < since:
            continue
        try:
            blocks.append(fetch_json(f'https://data.sec.gov/submissions/{f["name"]}', f['name']))
        except FileNotFoundError:
            print(f'  {cik}: older filings page {f["name"]} not cached; list starts '
                  f'{min(blocks[0]["filingDate"])}')
    rows = []
    for b in blocks:
        for i, form in enumerate(b['form']):
            rows.append({k: b[k][i] for k in ('form', 'filingDate', 'reportDate', 'accessionNumber',
                                               'primaryDocument', 'items')})
    return rows, min(min(b['filingDate']) for b in blocks)


def major_filings(sub, cik, fy_ends, weekly, since, events_since):
    """fy_ends: fiscal year ends from the 10-Ks, newest first."""
    rows, covered = all_filings(sub, cik, min(since, events_since))
    ends = sorted(D(e) for e in fy_ends)
    ends.append(next_year(ends[-1], weekly))
    ends.append(next_year(ends[-1], weekly))

    def fiscal(period):
        """(fiscal year, quarter) of a period end date."""
        p = D(period)
        fy_end = next(e for e in ends if e >= p - timedelta(days=3))
        prev = max([e for e in ends if e < fy_end] or [fy_end - timedelta(days=365)])
        return fy_label(fy_end), max(1, min(4, round((p - prev).days / 91.3)))

    # period ends of quarterly and annual reports, for matching an earnings release to its quarter
    period_ends = sorted({r['reportDate'] for r in rows if r['form'] in ('10-K', '10-Q') and r['reportDate']})
    # quarters not yet reported: one fiscal year after the same quarter's end a year earlier
    projected = {next_year(D(e), weekly).isoformat() for e in period_ends}
    # quarter ends not yet reported (projected) also count: an earnings release precedes its 10-Q
    out, events = [], []
    for r in rows:
        form, filed = r['form'], r['filingDate']
        if filed < events_since:
            continue
        acc = r['accessionNumber'].replace('-', '')
        index = f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{r["accessionNumber"]}-index.htm'
        rec = {'filed': filed, 'form': form, 'accn': r['accessionNumber'], 'url': index}
        if form in ('10-K', '10-Q', '10-K/A', '10-Q/A'):
            fy, q = fiscal(r['reportDate'])
            rec['period'] = r['reportDate']
            rec['cat'] = 'amend' if form.endswith('/A') else 'periodic'
            rec['desc'] = (f'{PERIODIC[form]}, fiscal {fy}' if form.startswith('10-K')
                           else f'{PERIODIC[form]}, Q{q} fiscal {fy}')
            rec['lag'] = (D(filed) - D(r['reportDate'])).days
            if not form.endswith('/A'):
                rec['url'] = f'https://www.sec.gov/ix?doc=/Archives/edgar/data/{cik}/{acc}/{r["primaryDocument"]}'
        elif form == 'DEF 14A':
            rec['cat'] = 'proxy'
            rec['desc'] = 'Proxy statement for the annual meeting of shareholders'
        elif form in ('8-K', '8-K/A'):
            items = [i for i in (r['items'] or '').split(',') if i in ITEMS_8K]
            if not items:
                continue
            rec['items'] = items
            rec['cat'] = 'k' + items[0].replace('.', '')
            descs = [f'Item {i}: {ITEMS_8K[i]}' for i in items]
            if '2.02' in items:
                prior = [e for e in period_ends if e < filed]
                # a release can precede the 10-Q/10-K of its quarter: use the latest quarter end before it
                q_ends = sorted(set(prior) | {e for e in projected if e < filed})
                if q_ends:
                    pe = q_ends[-1]
                    fy, q = fiscal(pe)
                    rec['period'] = pe
                    rec['lag'] = (D(filed) - D(pe)).days
                    descs[items.index('2.02')] = (f'Item 2.02: Earnings release, '
                                                  f'{"Q4 and full year, fiscal" if q == 4 else "Q" + str(q) + " fiscal"} {fy}')
            rec['desc'] = '; '.join(descs)
            if '2.02' in items and rec.get('period'):
                fy, q = fiscal(rec['period'])
                events.append({'date': filed, 'period': rec['period'], 'fy': fy, 'q': q, 'url': index})
        else:
            continue
        if filed >= since:
            out.append(rec)
    out.sort(key=lambda r: (r['filed'], r['form']), reverse=True)
    events.sort(key=lambda e: e['date'])
    # one release per quarter: when a quarter has more than one Item 2.02 8-K (e.g. a preliminary
    # update, then the results), keep the last one
    last = {(e['fy'], e['q']): e for e in events}
    events = [e for e in events if last[(e['fy'], e['q'])] is e]
    return {'since': since, 'covered': covered, 'rows': out}, events


# ---------------------------------------------------------------------------------------------
# Face financial statements of each 10-K

def filing_notes(cik, k):
    """The 10-K's notes and their R pages (statements.notes_index), or None if not fetched."""
    acc = k['accn'].replace('-', '')
    try:
        return ST.notes_index(fetch(f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/FilingSummary.xml',
                                    f'{acc}/FilingSummary.xml'))
    except FileNotFoundError:
        return None


def filing_statements(cik, k, defs):
    acc = k['accn'].replace('-', '')
    base = f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/'
    reports = []
    try:
        summary = fetch(base + 'FilingSummary.xml', f'{acc}/FilingSummary.xml')
    except FileNotFoundError:
        return reports
    for kind, rfile, short, role in ST.statement_reports(summary):
        try:
            st, d = ST.parse_report(fetch(base + rfile, f'{acc}/{rfile}'))
        except FileNotFoundError:
            continue
        # "Statements of Consolidated Operations (uah)": a combined filer's entity suffix
        st['title'] = re.sub(r'\s*\((?:[a-z]{2,5}|[A-Z]{2,5})\)$', '', st['title'])
        # a leading "Income Statement [Abstract]" heading row adds nothing
        while st['rows'] and st['rows'][0].get('abstract') and st['rows'][0]['label'].endswith('[Abstract]'):
            st['rows'].pop(0)
        ST.mark_grand_totals(kind, st['rows'])
        defs.update({c: v for c, v in d.items() if c not in defs})
        reports.append(dict(st, kind=kind, src=base + rfile))
    return reports


def segment_table(cik, k, fy_ends):
    acc = k['accn'].replace('-', '')
    base = f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/'
    stem = k['doc'].rsplit('.', 1)[0]
    try:
        inst = fetch(base + stem + '_htm.xml', f'{acc}/{stem}_htm.xml')
    except FileNotFoundError:
        return None
    lab = None
    for name in (stem + '_lab.xml', stem + '.xsd'):  # some filers embed the linkbases in the schema
        try:
            lab = fetch(base + name, f'{acc}/{name}')
            break
        except (FileNotFoundError, urllib.error.HTTPError):
            continue
    seg = SG.segment_revenue(inst, fy_ends, SG.labels(lab)) or {'basis': 'none'}  # read, but no breakdown
    seg['src'] = f'https://www.sec.gov/ix?doc=/Archives/edgar/data/{cik}/{acc}/{k["doc"]}'
    return seg


def quarterly(facts, concept, unit, end):
    """A three-month value ending on `end` (any filing), or None."""
    for x in facts['facts']['us-gaap'].get(concept, {}).get('units', {}).get(unit, []):
        if x['end'] == end and 'start' in x and 80 <= (D(end) - D(x['start'])).days <= 100:
            return x['val']
    return None


def earnings_actuals(facts, events, fy_ends):
    """Actual revenue and diluted EPS for the quarter each earnings release reports.
    Fourth quarters: revenue = fiscal year - first nine months (computed); EPS is not additive, so
    a fourth-quarter EPS is shown only if the company tagged a three-month value."""
    rev_concepts = ['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax']
    for ev in events:
        pe = ev['period']
        rev = next((v for c in rev_concepts for v in [quarterly(facts, c, 'USD', pe)] if v is not None), None)
        ev['revComputed'] = False
        if rev is None and pe in fy_ends:
            for c in rev_concepts:
                xs = facts['facts']['us-gaap'].get(c, {}).get('units', {}).get('USD', [])
                fy = next((x['val'] for x in xs if x['end'] == pe and 'start' in x and (D(pe) - D(x['start'])).days > 340), None)
                nine = next((x['val'] for x in xs if 'start' in x and 250 <= (D(x['end']) - D(x['start'])).days <= 280
                             and 0 < (D(pe) - D(x['end'])).days < 120 and D(x['start']) < D(pe) - timedelta(days=300)), None)
                if fy is not None and nine is not None:
                    rev, ev['revComputed'] = fy - nine, True
                    break
        ev['revenue'] = rev
        ev['eps'] = quarterly(facts, 'EarningsPerShareDiluted', 'USD/shares', pe)
    return events


# ---------------------------------------------------------------------------------------------

def build():
    today = date.today()
    out, defs = [], {}
    for ticker, name in COMPANIES:
        cik = cik_of(ticker)
        if cik is None:
            print(f'{ticker}: CIK not found, skipped')
            continue
        c10 = f'{cik:010d}'
        try:
            sub = fetch_json(f'https://data.sec.gov/submissions/CIK{c10}.json', f'sub_{c10}.json', live=True)
            facts = fetch_json(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c10}.json', f'cf_{c10}.json', live=True)
        except FileNotFoundError:
            print(f'{ticker}: not cached, skipped (offline)')
            continue
        cal = fiscal_calendar(sub, cik, today)
        tenks = cal.pop('tenks')
        link = cal.pop('link')
        fin = key_financials(facts, tenks, name)
        price_since = date(today.year - PRICE_YEARS, today.month, 1).isoformat()
        filings_, events = major_filings(sub, cik, cal['pastYearEnds'], cal['weekly'],
                                         (D(tenks[-1]['end']) - timedelta(days=cal['years'][0]['days'] - 1)).isoformat(),
                                         price_since)
        latest = tenks[0]
        shares_hist, shares_basis = shares_history(facts, date(today.year - PRICE_YEARS, today.month, 1).isoformat())
        addr = sub['addresses']['business']
        out.append({
            'ticker': ticker, 'name': name, 'legalName': sub['name'], 'cik': cik,
            'exchange': ', '.join(sorted(set(sub.get('exchanges') or []))),
            'sic': sub.get('sic'), 'sicDesc': sub.get('sicDescription'),
            'state': sub.get('stateOfIncorporation'),
            'hq': f"{addr['city'].title()}, {addr['stateOrCountry']}",
            'filer': sub.get('category'),
            'fye': fye_text(cal),
            'shares': dei_latest(facts, 'EntityCommonStockSharesOutstanding', latest['accn']),
            'float': dei_latest(facts, 'EntityPublicFloat', latest['accn']),
            'edgar': f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c10}&type=10-K',
            'tenks': [{'fy': fy_label(k['end']), 'end': k['end'], 'filed': k['filed'], 'accn': k['accn'],
                       'url': link(k), 'statements': filing_statements(cik, k, defs),
                       'rbase': f'https://www.sec.gov/Archives/edgar/data/{cik}/{k["accn"].replace("-", "")}/',
                       'notes': filing_notes(cik, k)} for k in tenks],
            'financials': fin,
            'prices': prices(ticker),
            'sharesHist': shares_hist,
            'sharesBasis': shares_basis,
            'filings': filings_,
            'earnings': earnings_actuals(facts, events, [e for e in cal['pastYearEnds']] + [k['end'] for k in tenks]),
            'segments': segment_table(cik, latest, [k['end'] for k in tenks]),
            'calendar': cal,
        })
        print(f'{ticker}: FY ends {[k["end"] for k in tenks]}')
    data = {'built': today.isoformat(), 'companies': out, 'kinds': ST.KINDS,
            'defs': {c: defs[c] for c in sorted(defs)}}
    html = TEMPLATE.read_text().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html)
    print('wrote', OUT.relative_to(ROOT))


if __name__ == '__main__':
    build()
