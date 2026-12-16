"""Segment revenue from a 10-K's XBRL instance.

Revenue facts carrying one dimension, the reportable-segment axis (us-gaap:StatementBusinessSegmentsAxis),
give revenue by segment. ASU 2023-07 filings often add srt:ConsolidationItemsAxis = OperatingSegmentsMember
to the same facts; that second dimension is accepted. A company with a single reportable segment
(for example an airline) has no such facts; then revenue by geographic area (srt:StatementGeographicalAxis)
is used and the table says so.

Member names come from the filing's label linkbase (terse label, else the standard label without
"[Member]"); the member's documentation label, when the company wrote one, describes the segment.
"""
import re
from datetime import date

from lxml import etree

XI = '{http://www.xbrl.org/2003/instance}'
XDI = '{http://xbrl.org/2006/xbrldi}'
LINK = '{http://www.xbrl.org/2003/linkbase}'
XLINK = '{http://www.w3.org/1999/xlink}'

REVENUE = ['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax',
           'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet']
SEGMENT_AXIS = 'us-gaap:StatementBusinessSegmentsAxis'
GEO_AXIS = 'srt:StatementGeographicalAxis'
PRODUCT_AXIS = 'srt:ProductOrServiceAxis'
OK_EXTRA = {('srt:ConsolidationItemsAxis', 'us-gaap:OperatingSegmentsMember')}


def labels(lab_bytes):
    """{'wmt:SamsClubUSMember': {'label': "Sam's Club U.S.", 'doc': '...'}} from a label linkbase
    (a _lab.xml file, or a schema with the linkbase embedded)."""
    out = {}
    if not lab_bytes:
        return out
    root = etree.fromstring(lab_bytes)
    for lab in root.iter(LINK + 'label'):
        key = lab.get(XLINK + 'label') or ''
        m = re.match(r'lab_([A-Za-z0-9\-]+)_([A-Za-z0-9]+)', key)
        if not m:
            continue
        name = f'{m.group(1)}:{m.group(2)}'
        role = (lab.get(XLINK + 'role') or '').rsplit('/', 1)[-1]
        text = ' '.join((lab.text or '').replace('\xa0', ' ').split())
        d = out.setdefault(name, {})
        if role in ('terseLabel', 'label', 'documentation'):
            d[role] = text
    return {k: {'label': v.get('terseLabel') or re.sub(r'\s*\[Member\]$', '', v.get('label', '')) or None,
                'doc': v.get('documentation')} for k, v in out.items()}


def camel(name):
    local = name.split(':', 1)[1]
    local = re.sub(r'(Segment)?Member$', '', local)
    return re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', ' ', local)


def segment_revenue(instance_bytes, fy_ends, lab):
    """Revenue by segment (or by geographic area, or by product or service) for the fiscal years ending on fy_ends (newest first)."""
    root = etree.fromstring(instance_bytes)
    ctx = {}
    for c in root.iter(XI + 'context'):
        p = c.find(XI + 'period')
        start, end = p.findtext(XI + 'startDate'), p.findtext(XI + 'endDate')
        if not start:
            continue
        dims = tuple(sorted((m.get('dimension'), m.text.strip()) for m in c.iter(XDI + 'explicitMember')))
        typed = c.find('.//' + XDI + 'typedMember') is not None
        ctx[c.get('id')] = (start, end, dims, typed)

    facts = {}  # (concept, end, dims) -> value, annual durations only
    for el in root:
        if not isinstance(el.tag, str) or el.get('contextRef') not in ctx:
            continue
        q = etree.QName(el)
        if q.localname not in REVENUE or 'us-gaap' not in (q.namespace or '') or el.get(f'{{{XI[1:-1]}}}nil'):
            continue
        start, end, dims, typed = ctx[el.get('contextRef')]
        if typed or end not in fy_ends or (date.fromisoformat(end) - date.fromisoformat(start)).days < 340:
            continue
        try:
            facts[(q.localname, end, dims)] = float(el.text)
        except (TypeError, ValueError):
            pass

    def by_axis(axis):
        """{concept: {member: {end: value}}} for facts on `axis` (plus an accepted second dimension)."""
        out = {}
        for (concept, end, dims), v in facts.items():
            mem = [m for a, m in dims if a == axis]
            rest = [d for d in dims if d[0] != axis]
            if len(mem) != 1 or any(d not in OK_EXTRA for d in rest):
                continue
            out.setdefault(concept, {}).setdefault(mem[0], {})[end] = v
        return out

    # single-segment companies: by geographic area, else by product or service (United: passenger, cargo, other)
    for axis, basis in ((SEGMENT_AXIS, 'segment'), (GEO_AXIS, 'geography'), (PRODUCT_AXIS, 'product')):
        found = by_axis(axis)
        for concept in REVENUE:
            members = found.get(concept, {})
            if len(members) < 2:
                continue
            totals = [facts.get((concept, e, ())) for e in fy_ends]
            mems = sorted(members.items(), key=lambda kv: -(kv[1].get(fy_ends[0]) or 0))
            rows = []
            for m, vals in mems:
                info = lab.get(m, {})
                rows.append({'member': m, 'label': info.get('label') or camel(m), 'doc': info.get('doc'),
                             'values': [vals.get(e) for e in fy_ends]})
            rows = [r for r in rows if not is_subtotal(r, rows)]
            rows = drop_overlaps(rows, totals[0])
            return {'basis': basis, 'axis': axis, 'concept': 'us-gaap:' + concept,
                    'ends': fy_ends, 'rows': rows, 'totals': totals}
    return None


def is_subtotal(r, rows):
    """True for a member that only adds up two or more others (e.g. "Total International")."""
    v = r['values'][0]
    parts = [o['values'][0] for o in rows if o is not r and o['values'][0] and v and o['values'][0] < v]
    return bool(v) and len(parts) >= 2 and any(abs(v - t) < 1 for t in subset_sums(parts))


def subset_sums(vals):
    sums = {0.0}
    for x in vals:
        sums |= {t + x for t in sums}
    return sums


def drop_overlaps(rows, total):
    """Rows that overshoot the total include a component of another row (United: "ancillary fees",
    part of passenger revenue). Keep the largest set of rows that adds up to the total."""
    vals = [r['values'][0] or 0 for r in rows]
    if not total or sum(vals) <= total + 0.5e6 or len(rows) > 12:
        return rows
    best = None
    for mask in range(1, 1 << len(rows)):
        pick = [i for i in range(len(rows)) if mask >> i & 1]
        if abs(sum(vals[i] for i in pick) - total) < 0.5e6 and (best is None or len(pick) > len(best)):
            best = pick
    return [rows[i] for i in best] if best else rows
