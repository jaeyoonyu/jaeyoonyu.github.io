// Company view: #TICKER shows one company's key figures and segment structure from data.json.
{
const COLORS = ['#c8371e', '#1f4e79', '#d9a521', '#2e7d4f', '#7a4b9c', '#e07b39', '#4a9bb5', '#8a8378', '#b5485d', '#5f6b2f', '#3d3d3d', '#9fc5e8'];
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
let DATA = null, loading = null;

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const mil = v => v == null ? '—' : (v < 0 ? '(' + Math.round(-v / 1e6).toLocaleString('en-US') + ')' : Math.round(v / 1e6).toLocaleString('en-US'));
const shr = v => v == null ? '—' : (v / 1e6).toLocaleString('en-US', {minimumFractionDigits: 1, maximumFractionDigits: 1});
const eps = v => v == null ? '—' : (v < 0 ? '(' + (-v).toFixed(2) + ')' : v.toFixed(2));
const pct = (a, b) => (a == null || !b) ? '—' : (a / b * 100).toFixed(1) + '%';
const fmtDate = s => { if (!s) return ''; const [y, m, d] = s.split('-').map(Number); return `${MONTHS[m - 1]} ${d}, ${y}`; };

function load() {
  if (!loading) loading = fetch('data.json')
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(d => (DATA = d), e => { loading = null; throw e; });
  return loading;
}

function nav(c) {
  const i = DATA.indexOf(c), prev = DATA[i - 1], next = DATA[i + 1];
  const groups = [...new Set(DATA.map(x => x.group))];
  const opts = groups.map(g => `<optgroup label="${esc(g)}">${DATA.filter(x => x.group === g).map(x =>
    `<option value="${esc(x.ticker)}"${x === c ? ' selected' : ''}>${esc(x.name)} (${esc(x.ticker)})</option>`).join('')}</optgroup>`).join('');
  return `<div class="nav"><a href="#list">← Company list</a>
    <select id="cosel" aria-label="Go to company">${opts}</select>
    <span class="pn">${prev ? `<a href="#${esc(prev.ticker)}" title="${esc(prev.name)}">← ${esc(prev.ticker)}</a>` : ''}${next ? `<a href="#${esc(next.ticker)}" title="${esc(next.name)}">${esc(next.ticker)} →</a>` : ''}</span></div>`;
}


const TLK = {
  list: {c: '#3b74b8', name: 'Listing / IPO', shape: 'circle'},
  corp: {c: '#d9a521', name: 'Merger / spin-off', shape: 'diamond'},
  ch11: {c: '#c8371e', name: 'Chapter 11', shape: 'square'},
  exit: {c: '#3d3d3d', name: 'Delisted / deregistered', shape: 'cross'},
  seg: {c: '#2e7d4f', name: 'Segment structure change', shape: 'triangle'},
};
function shape(k, x, y, r) {
  const c = TLK[k].c;
  if (k === 'list') return `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="#e7e4df" stroke-width="2"/>`;
  if (k === 'corp') return `<path d="M${x} ${y - r - 1}L${x + r + 1} ${y}L${x} ${y + r + 1}L${x - r - 1} ${y}Z" fill="${c}" stroke="#e7e4df" stroke-width="2"/>`;
  if (k === 'ch11') return `<rect x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" fill="${c}" stroke="#e7e4df" stroke-width="2"/>`;
  if (k === 'exit') return `<path d="M${x - r} ${y - r}L${x + r} ${y + r}M${x + r} ${y - r}L${x - r} ${y + r}" stroke="${c}" stroke-width="3"/>`;
  return `<path d="M${x} ${y - r - 1}L${x + r + 1} ${y + r}L${x - r - 1} ${y + r}Z" fill="${c}" stroke="#e7e4df" stroke-width="2"/>`;
}
function timelineView(c) {
  const T = c.timeline; if (!T) return '';
  const Y0 = 1993, Y1 = 2027, L = 110, W = 1000, R = 16;
  const yr = d => { const [y, m] = String(d).split('-'); return +y + ((+m || 1) - 1) / 12; };
  const X = v => L + (Math.min(Math.max(v, Y0), Y1) - Y0) / (Y1 - Y0) * (W - L - R);
  const ev = T.events;
  let g = '';
  for (let y = 1995; y <= 2025; y += 5) g += `<line x1="${X(y)}" x2="${X(y)}" y1="10" y2="112" stroke="#cfcac2"/><text x="${X(y)}" y="128" text-anchor="middle" font-size="12" fill="#5c5852">${y}</text>`;
  // 10-K band: fiscal years first..last; XBRL part darker
  const a = X(T.first || Y1), b = X((T.last || Y1 - 1) + 1), xb = X(Math.max(T.xbrl || (T.last || Y1) + 1, T.first || Y1));
  g += `<text x="0" y="31" font-size="13" fill="#141414">10-Ks on EDGAR</text>`;
  if (!T.first) g += `<text x="${L}" y="31" font-size="12" fill="#5c5852">No 10-K or 20-F yet</text>`;
  else {
  g += `<rect x="${a}" y="20" width="${Math.max(xb - a, 0)}" height="14" rx="2" fill="#b9b3a9"><title>10-Ks FY${T.first}–FY${(T.xbrl || T.last + 1) - 1}, before XBRL</title></rect>`;
  if (T.xbrl && T.xbrl <= T.last) g += `<rect x="${xb + 1}" y="20" width="${Math.max(b - xb - 1, 0)}" height="14" rx="2" fill="#3d3d3d"><title>10-Ks with XBRL FY${T.xbrl}–FY${T.last}</title></rect>`;
  g += `<text x="${a}" y="15" font-size="11" fill="#5c5852">FY${T.first}</text><text x="${b}" y="15" font-size="11" fill="#5c5852" text-anchor="end">FY${T.last}</text>`;
  if (T.xbrl && T.xbrl > T.first && T.xbrl <= T.last && xb - a > 60 && b - xb > 60) g += `<text x="${xb + 4}" y="46" font-size="11" fill="#5c5852">XBRL from FY${T.xbrl}</text>`;
  }
  // Chapter 11 spans
  const bk = ev.filter(e => e.k === 'ch11');
  if (bk.length) g += `<text x="0" y="67" font-size="13" fill="#141414">Chapter 11</text>`;
  bk.forEach(e => { const s = X(yr(e.d)), t = X(e.end ? yr(e.end) : yr(e.d) + 0.25);
    g += `<rect x="${s}" y="58" width="${Math.max(t - s, 6)}" height="12" rx="2" fill="#c8371e"><title>${esc(e.t)}</title></rect>`; });
  // events
  g += `<text x="0" y="99" font-size="13" fill="#141414">Events</text>`;
  ev.forEach(e => g += `<g><title>${esc(e.d)} · ${esc(e.t)}</title><rect x="${X(yr(e.d)) - 9}" y="85" width="18" height="22" fill="transparent"/>${shape(e.k, X(yr(e.d)), 95, 6)}</g>`);
  const used = [...new Set(ev.map(e => e.k))];
  const leg = `<div class="tl-leg"><span><i style="background:#b9b3a9"></i>10-K, before XBRL</span><span><i style="background:#3d3d3d"></i>10-K with XBRL</span>${used.map(k => `<span><svg width="14" height="14" viewBox="0 0 14 14">${shape(k, 7, 7, 4)}</svg>${TLK[k].name}</span>`).join('')}</div>`;
  const list = ev.length ? `<ol class="tl-list">${ev.map(e => `<li><svg width="14" height="14" viewBox="0 0 14 14">${shape(e.k, 7, 7, 4)}</svg><b>${esc(e.d)}</b> ${esc(e.t)}${e.end ? '' : ''}${e.link ? ` → <a href="#${esc(e.link)}">${esc(e.link)}</a>` : ''}</li>`).join('')}</ol>` : '<p class="empty">No listing, merger, bankruptcy or segment events recorded since EDGAR began.</p>';
  return `<h2>Timeline</h2><p class="sub2">EDGAR coverage and events, 1993 to today. Hover over a mark for detail; every event is listed below.</p>${leg}<div class="scroll"><svg class="tl" viewBox="0 0 ${W} 136" role="img" aria-label="Timeline of ${esc(c.name)}">${g}</svg></div>${list}`;
}


function filingsView(c) {
  const F = c.filings || []; if (!F.length) return '';
  const href = r => r[4] ? `https://www.sec.gov/Archives/edgar/data/${c.cik}/${r[3].replace(/-/g, '')}/${encodeURIComponent(r[4])}`
                         : `https://www.sec.gov/Archives/edgar/data/${c.cik}/${r[3].replace(/-/g, '')}/${r[3]}-index.htm`;
  const a = r => `<a href="${href(r)}" target="_blank" rel="noopener" title="${esc(r[0])} · accession ${esc(r[3])}${r[2] ? ' · period ' + esc(r[2]) : ''}">${esc(r[1])}</a>`;
  const tag = r => r[0] === '10-K' || r[0] === 'DEF 14A' ? '' : ` <small>${esc(r[0])}</small>`;
  const COLS = [['10-K', r => r[0].startsWith('10-K')], ['Proxy (DEF 14A)', r => r[0] === 'DEF 14A' || r[0] === 'DEFR14A']];
  const fys = [...new Set(F.map(r => r[5]))].sort((x, y) => y - x);
  const cell = rs => rs.length ? rs.map(r => a(r) + tag(r)).join('<br>') : '<span class="none">—</span>';
  const table = `<div class="scroll"><table class="fil"><thead><tr><th>FY</th>${COLS.map(([k]) => `<th>${k}</th>`).join('')}</tr></thead><tbody>${
    fys.map(fy => `<tr><td>FY${fy}</td>${COLS.map(([, f]) => `<td>${cell(F.filter(r => r[5] === fy && f(r)))}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const list = `<details class="fil-all"><summary>All ${F.length} filings, newest first</summary><table class="fil"><thead><tr><th>Filed</th><th>Form</th><th>Period</th><th>FY</th><th>Accession</th></tr></thead><tbody>${
    F.slice().reverse().map(r => `<tr><td>${a(r)}</td><td>${esc(r[0])}</td><td>${esc(r[2])}</td><td>FY${r[5]}</td><td><a href="https://www.sec.gov/Archives/edgar/data/${c.cik}/${r[3].replace(/-/g, '')}/${r[3]}-index.htm" target="_blank" rel="noopener">${esc(r[3])}</a></td></tr>`).join('')}</tbody></table></details>`;
  return `<h2>Filings on EDGAR</h2><p class="sub2">Every 10-K (including 10-K405 and 10-KT), 10-K/A, proxy statement (DEF 14A) and revised proxy (DEFR14A) under this CIK, linked to the document on EDGAR (or the filing index where EDGAR lists no main document). Amendments (10-K/A) and revised proxies (DEFR14A) are listed under the original, marked by form. A proxy statement sits with the fiscal year that ended just before it was filed. DEFA14A additional materials are not included.</p>${table}${list}`;
}

function keyFigures(c) {
  const ks = c.tenks, F = Object.fromEntries(c.financials.map(r => [r.key, r]));
  if (!ks.length) return '<p class="empty">No 10-K for FY2022 or later.</p>';
  const head = ks.map(k => `<th>FY${k.fy}<span class="d">ended ${esc(fmtDate(k.end))}<br><a href="${esc(k.url)}" target="_blank" rel="noopener">10-K</a> filed ${esc(fmtDate(k.filed))}</span></th>`).join('');
  const cell = (r, i, f) => {
    const v = r.values[i], con = r.concepts[i];
    const t = con ? (con.includes(':') ? con : 'us-gaap:' + con) + (r.asof && r.asof[i] ? ` as of ${r.asof[i]}` : '') + (r.classes && r.classes[i] > 1 ? ` (sum of ${r.classes[i]} share classes)` : '') : 'Not tagged in this 10-K';
    const parts = r.parts && r.parts[i];
    if (v == null && parts) return `<td title="${esc('No full-year figure: the year is split into two reporting periods (fresh-start accounting)')}">split<span class="pc">${parts.map(p => `${esc(fmtDate(p.start).replace(/, \d{4}$/, ''))}–${esc(fmtDate(p.end).replace(/, \d{4}$/, ''))}: ${f(p.val)}`).join('<br>')}</span></td>`;
    return `<td title="${esc(t)}">${f(v)}</td>`;
  };
  const row = (key, label, f, cls = '') => F[key] ? `<tr class="${cls}"><td>${esc(label)}</td>${ks.map((_, i) => cell(F[key], i, f)).join('')}</tr>` : '';
  const ratio = (label, a, b) => `<tr class="ratio"><td>${esc(label)}</td>${ks.map((_, i) => `<td>${pct(F[a].values[i], F[b].values[i])}</td>`).join('')}</tr>`;
  const flags = [];
  const sh = F.dilsh && F.dilsh.values.some(v => v) ? F.dilsh : F.shares;
  for (let i = 1; i < ks.length; i++) {
    const a = sh.values[i - 1], b = sh.values[i];
    if (a && b && (b / a > 1.5 || b / a < 0.67)) flags.push(`Share count changed from ${shr(a)}M (FY${ks[i - 1].fy}) to ${shr(b)}M (FY${ks[i].fy}): likely a stock split, reverse split or merger. EPS is not comparable across that change.`);
  }
  if (c.financials.some(r => r.parts)) flags.push('A fiscal year marked split has no full-year figure: after emerging from bankruptcy the company applied fresh-start accounting, so the 10-K reports a predecessor period and a successor period. The two are not added together because they are on different accounting bases.');
  if (F.opinc && F.opinc.values.every(v => v == null)) flags.push('Operating income is not tagged: this company does not present an operating income line.');
  if (F.shares && F.shares.classes && F.shares.classes.some(n => n > 1)) flags.push('Shares outstanding on the cover page are the sum of the share classes reported.');
  const rv = F.revenue.values, ni = F.ni.values, max = Math.max(...rv.map(v => Math.abs(v || 0)), ...ni.map(v => Math.abs(v || 0)));
  const bars = max ? `<div class="bars" aria-label="Revenue and net income by fiscal year">${ks.map((k, i) => `
      <div class="r"><span>FY${k.fy}</span><div style="width:${Math.max(0.5, Math.abs(rv[i] || 0) / max * 100)}%" title="Revenue $${mil(rv[i])}M"></div><span>${rv[i] == null ? '—' : '$' + mil(rv[i]) + 'M'}</span></div>
      <div class="r"><span></span><div class="n" style="width:${Math.max(0.5, Math.abs(ni[i] || 0) / max * 100)}%" title="Net income $${mil(ni[i])}M"></div><span>${mil(ni[i])}</span></div>`).join('')}</div>
      <p class="sub2">Dark bars: revenue. Red bars: net income (on the same scale).</p>` : '';
  return `<h2>Key figures</h2>
    <p class="sub2">$ in millions, except per-share amounts; shares in millions. Each fiscal year as originally reported in that year's own 10-K (SEC XBRL company facts). Hover over a figure for its XBRL element.</p>
    <div class="scroll"><table class="num"><thead><tr><th></th>${head}</tr></thead><tbody>
      ${row('revenue', 'Revenue', mil)}
      ${row('opinc', 'Operating income', mil)}
      ${F.opinc ? ratio('Operating margin', 'opinc', 'revenue') : ''}
      ${row('ni', 'Net income attributable to the company', mil)}
      ${ratio('Net margin', 'ni', 'revenue')}
      ${row('eps', 'Diluted EPS ($)', eps)}
      ${row('dilsh', 'Weighted-average diluted shares', shr)}
      ${row('shares', 'Shares outstanding (10-K cover page)', shr)}
    </tbody></table></div>
    ${flags.map(f => `<p class="flag">${esc(f)}</p>`).join('')}
    ${bars}`;
}

function trendView(c) {
  const T = (c.trend || []).filter(r => r.fy >= 2018);
  if (T.length < 2) return '';
  const W = 290, H = 150, L = 46, R = 8, TOP = 12, B = 22, n = T.length, bw = (W - L - R) / n;
  const x = i => L + bw * i + bw / 2;
  const tick = v => { const a = Math.abs(v); return (v < 0 ? '−' : '') + (a >= 1e12 ? (a / 1e12).toFixed(1).replace('.0', '') + 'T' : a >= 1e9 ? (a / 1e9).toFixed(a >= 1e10 ? 0 : 1) + 'B' : (a / 1e6).toFixed(0) + 'M'); };
  const nice = m => { if (m <= 0) return 1; const p = 10 ** Math.floor(Math.log10(m)); return [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= m); };
  const xlab = () => T.map((r, i) => (n <= 8 || i % 2 === 0 || i === n - 1) ? `<text x="${x(i)}" y="${H - 6}" text-anchor="middle">${String(r.fy).slice(2)}</text>` : '').join('');
  const fmt = v => v == null ? 'not tagged' : '$' + mil(v) + 'M';
  function bars(key, title, signed, key2, cap) {
    const vals = T.map(r => r[key]), v2 = key2 ? T.map(r => r[key2]) : [], all = vals.concat(v2);
    const hi = nice(Math.max(0, ...all.map(v => v ?? 0))), lo = signed ? -nice(Math.max(0, ...all.map(v => -(v ?? 0)))) : 0;
    const lo2 = lo === -1 && Math.min(...all.map(v => v ?? 0)) >= 0 ? 0 : lo;
    const y = v => TOP + (hi - v) / (hi - lo2) * (H - TOP - B);
    const grid = [hi, ...(lo2 < 0 && y(lo2) - y(0) > 12 ? [lo2] : [])].map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" class="g"/><text x="${L - 4}" y="${y(v) + 4}" text-anchor="end">${tick(v)}</text>`).join('');
    const one = (v, i, cx, w, color, name) => v == null ? '' :
      `<rect x="${cx - w / 2}" width="${w}" y="${Math.min(y(v), y(0))}" height="${Math.max(1, Math.abs(y(v) - y(0)))}" fill="${color(v)}"><title>FY${T[i].fy} ${name}: ${fmt(v)}</title></rect>`;
    const mainC = v => v < 0 ? '#c8371e' : '#1f4e79';
    const b = vals.map((v, i) => key2
      ? one(v, i, x(i) - bw * 0.19, bw * 0.36, mainC, title.split(' and ')[0]) + one(v2[i], i, x(i) + bw * 0.19, bw * 0.36, () => '#d9a521', 'operating cash flow')
      : (v == null ? `<text x="${x(i)}" y="${y(0) - 3}" text-anchor="middle" class="na">–</text>` : one(v, i, x(i), bw * 0.64, mainC, title))).join('');
    return `<figure class="tr"><figcaption>${cap || title}</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title} by fiscal year">${grid}<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" class="z"/><text x="${L - 4}" y="${y(0) + 4}" text-anchor="end">0</text>${b}${xlab()}</svg></figure>`;
  }
  const lev = T.map(r => r.liab != null && r.assets ? r.liab / r.assets : null);
  const top = Math.max(1, ...lev.map(v => v ?? 0)), hi = Math.ceil(top * 4) / 4;
  const y = v => TOP + (hi - v) / hi * (H - TOP - B);
  const grid = [0, 0.5, 1, ...(hi > 1 ? [hi] : [])].map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" class="${v === 1 ? 'one' : v === 0 ? 'z' : 'g'}"/><text x="${L - 4}" y="${y(v) + 4}" text-anchor="end">${v.toFixed(2)}</text>`).join('');
  let path = '', pen = false;
  lev.forEach((v, i) => { if (v == null) { pen = false; return; } path += (pen ? 'L' : 'M') + x(i).toFixed(1) + ',' + y(v).toFixed(1); pen = true; });
  const dots = lev.map((v, i) => v == null ? '' : `<circle cx="${x(i)}" cy="${y(v)}" r="3.2" fill="${v > 1 ? '#c8371e' : '#1f4e79'}"><title>FY${T[i].fy} liabilities / assets: ${v.toFixed(2)}</title></circle>`).join('');
  const levFig = `<figure class="tr"><figcaption>Leverage: total liabilities / total assets</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Leverage by fiscal year">${grid}<path d="${path}" fill="none" stroke="#1f4e79" stroke-width="2"/>${dots}${xlab()}</svg></figure>`;
  const de = T.map(r => r.debt != null && r.eq > 0 ? r.debt / r.eq : null);
  let deFig = '';
  if (T.some(r => r.debt != null)) {
    const dtop = Math.max(0.5, ...de.map(v => v ?? 0)), st = nice(dtop / 4), dhi = Math.ceil(dtop / st - 1e-9) * st;
    const dy = v => TOP + (dhi - v) / dhi * (H - TOP - B);
    const ticks = []; for (let v = 0; v <= dhi + 1e-9; v += st) ticks.push(v);
    const dg = ticks.map(v => `<line x1="${L}" x2="${W - R}" y1="${dy(v)}" y2="${dy(v)}" class="${v === 0 ? 'z' : 'g'}"/><text x="${L - 4}" y="${dy(v) + 4}" text-anchor="end">${+v.toFixed(2)}</text>`).join('');
    let dp = '', dpen = false;
    de.forEach((v, i) => { if (v == null) { dpen = false; return; } dp += (dpen ? 'L' : 'M') + x(i).toFixed(1) + ',' + dy(v).toFixed(1); dpen = true; });
    const dd = T.map((r, i) => de[i] != null ? `<circle cx="${x(i)}" cy="${dy(de[i])}" r="3.2" fill="#1f4e79"><title>FY${r.fy} debt / equity: ${de[i].toFixed(2)}</title></circle>`
      : r.debt != null && r.eq != null && r.eq <= 0 ? `<text x="${x(i)}" y="${TOP + 8}" text-anchor="middle" class="neq"><title>FY${r.fy}: equity is negative ($${mil(r.eq)}M), so the ratio is not meaningful</title>neg</text>` : '').join('');
    deFig = `<figure class="tr"><figcaption>Debt / equity</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Debt to equity by fiscal year">${dg}<path d="${dp}" fill="none" stroke="#1f4e79" stroke-width="2"/>${dd}${xlab()}</svg></figure>`;
  }
  const dTitle = r => r.debtParts ? ` title="${esc(r.debtParts.map(([k, v]) => 'us-gaap:' + k + ' ' + mil(v)).join(' + '))}"` : '';
  const calc = T.some(r => r.liabCalc);
  const cells = (f, cls = () => '') => T.map(r => `<td${cls(r)}>${f(r)}</td>`).join('');
  const table = `<div class="scroll"><table class="num tt"><thead><tr><th></th>${T.map(r => `<th title="Fiscal year ended ${esc(r.end)}">FY${r.fy}</th>`).join('')}</tr></thead><tbody>
    <tr><td>Revenue</td>${cells(r => r.split ? 'split' : mil(r.rev))}</tr>
    <tr><td>Net income attributable to the company</td>${cells(r => r.split ? 'split' : mil(r.ni))}</tr>
    <tr><td>Operating cash flow</td>${cells(r => mil(r.ocf))}</tr>
    <tr><td>Capital expenditures</td>${cells(r => mil(r.capex))}</tr>
    <tr><td>Free cash flow</td>${cells(r => mil(r.fcf), r => r.fcf < 0 ? ' class="neg"' : '')}</tr>
    <tr><td>Total assets</td>${cells(r => mil(r.assets))}</tr>
    <tr><td>Total liabilities</td>${cells(r => mil(r.liab), r => r.liabCalc ? ' title="Total assets minus total equity: no total-liabilities line is tagged"' : '')}</tr>
    <tr><td>Total debt</td>${cells(r => mil(r.debt), dTitle)}</tr>
    <tr><td>Total equity</td>${cells(r => mil(r.eq))}</tr>
    <tr class="ratio"><td>Liabilities / assets</td>${cells(r => r.liab != null && r.assets ? (r.liab / r.assets).toFixed(2) : '—', r => r.liab > r.assets ? ' class="neg"' : '')}</tr>
    <tr class="ratio"><td>Debt / equity</td>${cells(r => r.debt == null ? '—' : r.eq > 0 ? (r.debt / r.eq).toFixed(2) : 'neg. equity', r => r.debt != null && !(r.eq > 0) ? ' class="neg"' : '')}</tr>
    <tr class="ratio"><td>Net margin</td>${cells(r => pct(r.ni, r.rev))}</tr>
  </tbody></table></div>`;
  return `<h2>Trend since FY2018</h2>
    <p class="sub2">$ in millions. Each fiscal year as first reported in that year's own annual report (SEC XBRL company facts). Years before a company's first 10-K come from the comparative columns of its first one.${calc ? ' Where no total-liabilities line is tagged, liabilities are total assets minus total equity (including noncontrolling interests).' : ''} A liabilities/assets ratio above 1 (red) means negative equity. Total debt is the sum of the balance-sheet debt elements the company tagged (noncurrent and current debt, short-term borrowings, commercial paper; finance leases where they are tagged together with debt; operating lease liabilities excluded). Hover over a debt figure to see the elements. Debt tagged only in company-specific elements is missed (Ford, KB Home, and finance-arm debt such as CarMax Auto Finance). Debt/equity uses total equity including noncontrolling interests and is not shown when equity is negative. Operating cash flow is net cash from operating activities. Free cash flow is operating cash flow minus purchases of property, plant and equipment; it is not shown where capital expenditures are tagged only in company-specific elements (Verizon, Lyft, Spirit FY2020–24). Hover over bars and points for values.</p>
    <div class="trs">${bars('rev', 'Revenue', false)}${bars('ni', 'Net income and operating cash flow', true, 'ocf', '<i class="sw" style="background:#1f4e79"></i>Net income <i class="sw" style="background:#d9a521"></i>Operating cash flow')}${bars('fcf', 'Free cash flow', true)}${levFig}${deFig}</div>
    ${table}`;
}

function segmentView(c) {
  const s = c.segments;
  if (!s || !s.basis) return `<h2>Segment structure</h2><p class="sub2">${esc(s ? s.title : 'Not built')}. The 10-K's XBRL tags no revenue by segment, product or region that adds up.</p>`;
  const ys = s.years;
  // one row per XBRL member, newest 10-K's order first, then members dropped earlier
  const order = [], label = {}, doc = {};
  for (const y of [...ys].reverse()) for (const r of y.rows || []) { const k = r.key || r.member; if (!order.includes(k)) { order.push(k); label[k] = r.label; } }
  const color = Object.fromEntries(order.map((m, i) => [m, i < COLORS.length ? COLORS[i] : '#a39d94']));
  // two members with the same label: show the XBRL member too
  const seen = {};
  order.forEach(m => { seen[label[m]] = (seen[label[m]] || 0) + 1; });
  order.forEach(m => { if (seen[label[m]] > 1) label[m] += ` (${m})`; });
  const sums = ys.map(y => (y.rows || []).reduce((a, r) => a + (r.value || 0), 0));
  const head = ys.map(y => `<th>FY${y.fy}<span class="d"><a href="${esc(y.url)}" target="_blank" rel="noopener">10-K</a></span></th>`).join('');
  const body = order.map(m => `<tr><td><span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:${color[m]};margin-right:8px"></span>${esc(label[m])}</td>${ys.map((y, i) => {
    const r = (y.rows || []).find(x => (x.key || x.member) === m);
    return r ? `<td title="${esc(r.member)}${r.label !== label[m] ? ' · ' + esc(r.label) : ''}">${mil(r.value)}<span class="pc">${pct(r.value, sums[i])}</span></td>` : '<td class="none">—</td>';
  }).join('')}</tr>`).join('');
  const tot = `<tr class="tot"><td>Sum of the rows</td>${ys.map((y, i) => `<td>${y.rows ? mil(sums[i]) : '—'}</td>`).join('')}</tr>
    <tr class="ratio"><td>Total revenue tagged with it</td>${ys.map(y => `<td title="${esc(y.concept || '')}">${mil(y.total)}</td>`).join('')}</tr>`;
  const mix = `<div class="legend">${order.map(m => `<span style="--c:${color[m]}">${esc(label[m])}</span>`).join('')}</div>
    <div class="mix">${ys.map((y, i) => `<div class="yr"><span>FY${y.fy}</span><div class="bar2">${order.map(m => (y.rows || []).find(x => (x.key || x.member) === m)).filter(Boolean).map(r =>
      `<i style="width:${(r.value || 0) / (sums[i] || 1) * 100}%;background:${color[r.key || r.member]}" title="${esc(r.label)}: ${pct(r.value, sums[i])}"></i>`).join('')}</div></div>`).join('')}</div>`;
  const chg = s.changes.length
    ? `<ul class="chg">${s.changes.flatMap(x => x.notes.map(n => `<li><b>FY${x.fy} 10-K</b>${esc(n)}</li>`)).join('')}</ul>`
    : '<p class="sub2">No changes in the breakdown between these 10-Ks: same XBRL members, same revenue element, prior year not restated.</p>';
  const missing = ys.filter(y => !y.rows).map(y => 'FY' + y.fy);
  const over = ys.filter((y, i) => y.rows && y.total && sums[i] > y.total * 1.01).map(y => 'FY' + y.fy);
  const under = ys.filter((y, i) => y.rows && y.total && sums[i] < y.total * 0.99).map(y => 'FY' + y.fy);
  const recon = (over.length ? `<p class="flag">The rows add up to more than total revenue in ${over.join(', ')}: ${s.basis === 'segment' ? 'segment revenue includes sales between segments, which are eliminated in consolidation' : 'some rows overlap (a category is tagged both on its own and within a broader group)'}.</p>` : '')
    + (under.length ? `<p class="flag">The rows add up to less than total revenue in ${under.join(', ')}: some revenue (corporate, other activities, or items not tagged by segment) is outside these rows.</p>` : '');
  return `<h2>Segment structure</h2>
    <p class="sub2">${esc(s.title)}. Each column is that fiscal year as reported in its own 10-K. $ in millions; the small figure is the share of the year's total. Hover over a figure for its XBRL member.</p>
    ${missing.length ? `<p class="flag">No breakdown tagged in the ${missing.join(', ')} 10-K${missing.length > 1 ? 's' : ''}.</p>` : ''}
    <div class="scroll"><table class="num"><thead><tr><th></th>${head}</tr></thead><tbody>${body}${tot}</tbody></table></div>${recon}
    <h3 style="margin:22px 0 6px;font-size:17px">Mix over time</h3>${mix}
    <h3 style="margin:22px 0 6px;font-size:17px">Changes between 10-Ks</h3>${chg}`;
}

function render(c) {
  const meta = `<p class="meta">${esc(c.ticker)} · ${esc(c.group)} · ${esc(c.legal)} · CIK <a href="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${String(c.cik).padStart(10, '0')}&type=10-K" target="_blank" rel="noopener">${esc(c.cik)}</a> · ${esc(c.fye)} year end</p>`;
  const note = c.note ? `<p class="flag">${esc(c.note)}</p>` : '';
  const rel = (c.related || []).length ? `<p class="rel"><b>Related by merger or spin-off:</b> ${c.related.map(([t, why]) => {
    const o = DATA.find(x => x.ticker === t);
    return `<a href="#${esc(t)}">${esc(o ? o.name : t)} (${esc(t)})</a> <span>${esc(why)}</span>`;
  }).join(' · ')}</p>` : '';
  if (c.error) return `${nav(c)}<h1>${esc(c.name)}</h1>${meta}${note}${rel}${timelineView(c)}${trendView(c)}<p class="empty">No XBRL figures: ${esc(c.error)}.</p>${filingsView(c)}`;
  return `${nav(c)}<h1>${esc(c.name)}</h1>${meta}${note}${rel}${timelineView(c)}${trendView(c)}${keyFigures(c)}${segmentView(c)}${filingsView(c)}`;
}

function route() {
  const t = decodeURIComponent(location.hash.slice(1));
  const box = document.getElementById('co');
  if (!t || !/^[A-Z][A-Z.-]{0,9}$/.test(t)) { document.body.classList.remove('view'); return; }
  document.body.classList.add('view');
  if (!DATA) {
    box.innerHTML = '<p class="empty">Loading company data…</p>';
    load().then(route, e => { box.innerHTML = `<p class="empty">Could not load the company data (${esc(e.message)}). <a href="#list">Back to the list</a></p>`; });
    return;
  }
  const c = DATA.find(x => x.ticker === t);
  box.innerHTML = c ? render(c) : `<p class="empty">No company with ticker ${esc(t)}. <a href="#list">Back to the list</a></p>`;
  const sel = document.getElementById('cosel');
  if (sel) sel.addEventListener('change', () => { location.hash = sel.value; });
  window.scrollTo(0, 0);
}
addEventListener('hashchange', route);
route();
}
