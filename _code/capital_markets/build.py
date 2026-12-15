"""Build capital-markets/index.html: a standalone page for ACC250 / ACC531 built from SEC EDGAR.

Run from the repo root:  python _code/capital_markets/build.py [--refresh]

Data (all from SEC EDGAR, fetched at build time, cached in _code/capital_markets/cache/):
  * submissions API  (data.sec.gov/submissions/CIK##########.json): company profile and the list of
    10-K / 10-Q filings (period end = reportDate, filed = filingDate)
  * companyfacts API (data.sec.gov/api/xbrl/companyfacts/CIK##########.json): XBRL facts. Each
    fiscal year's numbers are taken from that year's own 10-K (as originally reported).

The SEC asks automated clients to identify themselves. Set SEC_USER_AGENT to "Name email" before
running; a generic value is used otherwise. --refresh ignores the cache.

The data is embedded in the page, so the page is one file that works offline.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CACHE = HERE / 'cache'
OUT = ROOT / 'capital-markets' / 'index.html'
TEMPLATE = HERE / 'template.html'

# Ticker, CIK, short name used in labels. Order = order of the company buttons.
COMPANIES = [
    ('WMT', 104169, 'Walmart'),
    ('COST', 909832, 'Costco'),
    ('ORCL', 1341439, 'Oracle'),
    ('UAL', 100517, 'United Airlines'),
]
YEARS = 3  # most recent fiscal years (10-Ks) to show

UA = os.environ.get('SEC_USER_AGENT', 'edu-course-tool research@example.com')
REFRESH = '--refresh' in sys.argv


def fetch_json(url, name):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / name
    if path.exists() and not REFRESH:
        return json.loads(path.read_text())
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    path.write_bytes(data)
    time.sleep(0.2)  # SEC fair access: well under 10 requests a second
    return json.loads(data)


D = date.fromisoformat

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
        return {'fy': end.year, 'start': (start + timedelta(days=1)).isoformat(),
                'end': end.isoformat(), 'days': (end - start).days,
                'complete': not rows[-1]['expected'], 'quarters': label(rows, start)}

    return {'weekly': weekly, 'years': [fy(done, prev_end, done_end), fy(cur, done_end, cur_end)],
            'pastYearEnds': [e.isoformat() for e in ends[:YEARS + 1]],
            'tenks': tenks[:YEARS], 'link': link}


def fye_text(cal):
    """Plain description of the fiscal year end."""
    end = D(cal['years'][0]['end'])
    if cal['weekly']:
        day = end.strftime('%A')
        return f'52/53-week year ending on a {day} near the end of {end.strftime("%B")}'
    return end.strftime('%B ') + str(end.day)


# ---------------------------------------------------------------------------------------------

def build():
    today = date.today()
    out = []
    for ticker, cik, name in COMPANIES:
        c10 = f'{cik:010d}'
        sub = fetch_json(f'https://data.sec.gov/submissions/CIK{c10}.json', f'sub_{c10}.json')
        facts = fetch_json(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c10}.json', f'cf_{c10}.json')
        cal = fiscal_calendar(sub, cik, today)
        tenks = cal.pop('tenks')
        link = cal.pop('link')
        fin = key_financials(facts, tenks, name)
        latest = tenks[0]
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
            'tenks': [{'fy': D(k['end']).year, 'end': k['end'], 'filed': k['filed'], 'accn': k['accn'],
                       'url': link(k)} for k in tenks],
            'financials': fin,
            'calendar': cal,
        })
        print(f'{ticker}: FY ends {[k["end"] for k in tenks]}')
    data = {'built': today.isoformat(), 'companies': out}
    html = TEMPLATE.read_text().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html)
    print('wrote', OUT.relative_to(ROOT))


if __name__ == '__main__':
    build()
