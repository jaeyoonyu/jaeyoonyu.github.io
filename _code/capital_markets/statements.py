"""Financial statements as the SEC renders them from a 10-K's XBRL (the R files of a filing).

For each 10-K: FilingSummary.xml lists the filing's reports; the ones in the "Statements" menu are
the face financial statements. Each report (R2.htm, R3.htm, ...) is the SEC's rendering of one
statement: its rows in the company's presentation order with the company's labels, the values, and,
for every row, the XBRL element it reports (with the element's definition, authoritative references,
balance type and period type in a hidden block at the bottom of the file).
"""
import re
import xml.etree.ElementTree as ET

from lxml import html as LH

# Statement kinds shown, in display order: key, tab label
KINDS = [('is', 'Income statement'), ('bs', 'Balance sheet'), ('cf', 'Cash flows')]


def classify(name):
    """Statement kind from the report's short name, or None for one not shown."""
    n = name.upper()
    if 'PARENTHETICAL' in n:
        return None
    if 'CASH FLOW' in n:
        return 'cf'
    if any(k in n for k in ('BALANCE SHEET', 'FINANCIAL POSITION', 'FINANCIAL CONDITION')):
        return 'bs'
    if 'COMPREHENSIVE' in n and not any(k in n for k in ('OPERATIONS AND', 'INCOME AND', 'EARNINGS AND')):
        return 'ci'
    if any(k in n for k in ('INCOME', 'OPERATIONS', 'EARNINGS')) and 'EQUITY' not in n:
        return 'is'
    if any(k in n for k in ('EQUITY', 'STOCKHOLDERS', 'SHAREHOLDERS')):
        return 'eq'
    return None


def statement_reports(filing_summary_xml):
    """[(kind, R file name, short name, role)] for the first statement of each kind shown.

    A combined 10-K (parent and subsidiary, e.g. United Airlines Holdings and United Airlines, Inc.)
    lists the parent's statements first; the first of each kind is the parent's."""
    root = ET.fromstring(filing_summary_xml)
    found = {}
    for rep in root.find('MyReports'):
        if rep.findtext('MenuCategory') != 'Statements':
            continue
        kind = classify(rep.findtext('ShortName') or '')
        if kind == 'ci' and 'is' not in found and 'ci' not in found:
            # one combined statement titled "comprehensive income" (Deckers): it holds the income
            # statement, so it stands in for one unless a separate income statement follows
            found['ci'] = ('is', rep.findtext('HtmlFileName'), rep.findtext('ShortName'), rep.findtext('Role'))
        if kind in dict(KINDS) and kind not in found:
            found[kind] = (kind, rep.findtext('HtmlFileName'), rep.findtext('ShortName'), rep.findtext('Role'))
    if 'is' not in found and 'ci' in found:
        found['is'] = found['ci']
    return [found[k] for k, _ in KINDS if k in found]


SMALL = {'of', 'and', 'the', 'in', 'to', 'for', 'on', 'a', 'an', 'or', 'by', 'at', 'from', 'with', 'vs'}
ACRONYMS = {'us', 'u.s.', 'gaap', 'ceo', 'llc', 'ii', 'iii', 'iv', 'ppe'}


def unshout(t):
    """Title case for a title some filers write in capitals ("ACCRUED LIABILITIES")."""
    if not t.isupper():  # still lower the small words of "Consolidated Statements Of Income"
        return re.sub(r'(?<=\S )(Of|And|The|In|To|For|On)(?= )', lambda m: m.group(1).lower(), t)

    def word(i, w):
        if w in ACRONYMS:
            return w.upper()
        if i and w in SMALL:
            return w
        return '-'.join(p[:1].upper() + p[1:] for p in w.split('-'))
    return ' '.join(word(i, w) for i, w in enumerate(t.lower().split()))
DEFREF = re.compile(r"defref_([A-Za-z0-9\-]+?)_(\w+)'")


def _text(el):
    return ' '.join(el.text_content().replace('\xa0', ' ').split())


def parse_report(r_html):
    """One R file: title, unit note, columns, rows, and the definitions of the elements it uses."""
    doc = LH.fromstring(r_html)
    table = doc.xpath('//table[@class="report"]')[0]
    trs = table.xpath('./tr')

    # header: title cell ("Consolidated Statements of Income - USD ($) / shares in Millions, ...")
    tl = table.xpath('.//th[@class="tl"]')[0]
    parts = [p.strip() for p in tl.xpath('.//strong')[0].itertext() if p.strip()]
    title = re.sub(r'\s+-\s+USD \(\$\)\s*$', '', parts[0]).strip()
    units = parts[1] if len(parts) > 1 else ''
    title = unshout(title)

    # column headers: one row of dates, or a row of period groups ("12 Months Ended") over a row of dates
    head = [tr for tr in trs if tr.xpath('./th')]
    if len(head) >= 2:
        groups = []
        for th in head[0].xpath('./th[@class="th"]'):
            groups += [_text(th)] * int(th.get('colspan', 1))
        dates = [_text(th) for th in head[1].xpath('./th[@class="th"]')]
    else:
        dates = [_text(th) for th in head[0].xpath('./th[@class="th"]')]
        groups = [''] * len(dates)
    columns = [{'group': g, 'date': d} for g, d in zip(groups, dates)]

    rows, used = [], []
    for tr in trs:
        cls = tr.get('class') or ''
        if not cls.startswith('r'):
            continue
        tds = tr.xpath('./td')
        pl = tds[0]
        m = DEFREF.search(LH.tostring(pl, encoding='unicode'))
        concept = f'{m.group(1)}:{m.group(2)}' if m else None
        label = _text(pl)
        vals = []
        for td in tds[1:]:
            c = td.get('class') or ''
            if c in ('th',):  # footnote-marker column
                continue
            if c.startswith('num') or c.startswith('text'):
                v = _text(td)
                vals.append(v or None)
        row = {'label': label, 'concept': concept, 'values': vals,
               'total': cls in ('reu', 'rou'),
               'abstract': bool(pl.xpath('.//strong')) or (concept or '').endswith('Abstract'),
               'custom': 'custom' in (pl.get('class') or '')}
        rows.append(row)
        if concept and m:
            used.append(f'defref_{m.group(1)}_{m.group(2)}')

    defs = {}
    for ref in set(used):
        box = doc.xpath(f'//table[@id="{ref}"]')
        if not box:
            continue
        defs[ref[len('defref_'):].replace('_', ':', 1)] = parse_definition(box[0])
    return {'title': title, 'units': units, 'columns': columns, 'rows': rows}, defs


def parse_definition(box):
    out = {}
    for a in box.xpath('.//a'):
        name = _text(a)
        div = a.getnext()
        if div is None:
            continue
        if name.endswith('Definition'):
            out['definition'] = _text(div)
        elif name.endswith('References'):
            out['refs'] = asc_refs(div)
        elif name.endswith('Details'):
            for tr in div.xpath('.//tr'):
                tds = tr.xpath('./td')
                if len(tds) == 2:
                    k = _text(tds[0]).rstrip(':')
                    v = _text(tds[1])
                    key = {'Data Type': 'type', 'Balance Type': 'balance', 'Period Type': 'period'}.get(k)
                    if key:
                        out[key] = v
    return out


def asc_refs(div, limit=4):
    """Distinct ASC citations, e.g. 'ASC 606-10-50-4', with their FASB links."""
    seen, out = set(), []
    for m in re.finditer(r'-URI (https://asc\.fasb\.org/\S+?/([0-9A-Z]+-[0-9A-Z]+-[0-9A-Z]+-[0-9A-Z]+))(?=\s|<|$)',
                         LH.tostring(div, encoding='unicode').replace('<br>', ' ')):
        code = m.group(2)
        if code not in seen:
            seen.add(code)
            out.append({'cite': f'ASC {code}', 'url': m.group(1)})
        if len(out) == limit:
            break
    return out


# rows that close a statement get a double rule (10-K style)
GRAND = {'us-gaap:Assets', 'us-gaap:LiabilitiesAndStockholdersEquity'}


def mark_grand_totals(kind, rows):
    if kind == 'bs':
        for r in rows:
            if r['concept'] in GRAND:
                r['grand'] = True
    elif kind == 'is':
        ni = [r for r in rows if r['concept'] == 'us-gaap:NetIncomeLoss' and any(r['values'])]
        if ni:
            ni[0]['grand'] = True
    elif kind == 'cf':
        cash = [r for r in rows if (r['concept'] or '').startswith('us-gaap:CashCashEquivalents')
                and 'end' in r['label'].lower()]
        if cash:
            cash[-1]['grand'] = True
    return rows


def notes_index(filing_summary_xml):
    """The 10-K's notes as the SEC renders them, each with the reports that hang off it:
    [{t: title, r: R file of the note's text block (Level 1), pol: [R], tab: [R] (Level 3 tables),
      det: [[short name, R]] (Level 4 details)}]. Policies and tables name their note by ParentRole;
    details only by their short name ("<note title> - <schedule> (Details)")."""
    root = ET.fromstring(filing_summary_xml)
    reps = [r for r in root.find('MyReports') if r.findtext('HtmlFileName')]
    notes, by_role = [], {}
    for r in reps:
        if r.findtext('MenuCategory') == 'Notes':
            n = {'t': r.findtext('ShortName').strip(), 'r': r.findtext('HtmlFileName'), 'pol': [], 'tab': [], 'det': []}
            n['key'] = n['t'].lower()
            notes.append(n)
            by_role[r.findtext('Role')] = n
    by_title = sorted(notes, key=lambda n: -len(n['t']))  # longest title first: "Leases" vs "Leases - Lessor"

    def owner(short):
        base = re.sub(r'\s*\((Policies|Tables|Details)\)\s*$', '', short, flags=re.I)
        low = base.lower()
        for n in by_title:
            k = n['key']
            if low == k or low.startswith(k + ' - ') or low.startswith(k + ' ('):
                return n, base[len(k):].lstrip(' -') or None
        return None, None

    for r in reps:
        cat, short, f = r.findtext('MenuCategory'), (r.findtext('ShortName') or '').strip(), r.findtext('HtmlFileName')
        if cat not in ('Policies', 'Tables', 'Details'):
            continue
        n = by_role.get(r.findtext('ParentRole'))
        rest = None
        if n is None:
            n, rest = owner(short)
        if n is None:
            continue
        if cat == 'Policies':
            n['pol'].append(f)
        elif cat == 'Tables':
            n['tab'].append(f)
        else:
            if rest is None:
                rest = owner(short)[1]
            n['det'].append([rest or re.sub(r'\s*\(Details\)\s*$', '', short), f])
    for n in notes:
        del n['key']
        n['t'] = unshout(n['t'])
        n['det'] = [[unshout(t), f] for t, f in n['det']]
    return notes
