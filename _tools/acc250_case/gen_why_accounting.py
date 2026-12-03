#!/usr/bin/env python3
"""Last lecture: Why Accounting Matters (same economic substance, different accounting numbers).

Usage (from the repo root): python _tools/acc250_case/gen_why_accounting.py
Writes assets/ACC250/Why-Accounting-Matters.html (Beamer look, 4:3).
CSS and navigation come from gen_berkshire_slides.py; helpers from _tools/letters/slide_content.py.
Topics follow the handouts: Ch7 FIFO vs. LIFO, Ch9 SLM vs. DDM, Ch8 % of credit sales, Ch11 treasury stock and EPS.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, '_tools', 'letters'))
from slide_content import EX, JE, UL, OL

M = '&minus;'
FOOT_L = 'ACC250: Intro to Financial Accounting'
FOOT_M = 'Why Accounting Matters'

tpl = open(os.path.join(HERE, 'gen_berkshire_slides.py')).read()
CSS = tpl.split('<style>\n')[1].split('</style>')[0].replace('{{', '{').replace('}}', '}')
JS = tpl.split('<script>\n')[1].split('</script>')[0].replace('{{', '{').replace('}}', '}')
CSS += '''
.s:not(.title) .body { display:flex; flex-direction:column; justify-content:center; padding-bottom:30px; }
.s:not(.title) .body > * { flex:none; }
.s:not(.title) .body > .rbox.je { align-self:flex-start; }
.tsub { font-size:28px; color:#000; margin:-34px 0 46px; }
table.bt { min-width:0; }
table.bt.sm { font-size:25px; margin:8px auto 10px; }
table.bt.sm th, table.bt.sm td { padding:4px 18px; }
table.bt th.r { text-align:right; }
table.bt th, table.bt td { white-space:nowrap; }
.rbox.je { margin:12px 0; font-size:27px; }
.rbox.je tr.gap td { height:12px; }
.note { font-size:20px; margin-top:14px; }
.lead { margin:.1em 0 .2em; }
@media print { @page { size:1200px 900px; margin:0; } html, body { height:auto; overflow:visible; background:#fff; }
  #stage { width:1200px; height:auto; } .s { display:block !important; position:relative; width:1200px; height:900px; page-break-after:always; break-after:page; } }
'''


def TB(head, rows, hl=None, small=True):
    """Booktabs table: first column left, the rest right-aligned. hl: {row index: 'yel' | 'pink'}."""
    hl = hl or {}
    c = lambda k: ' class=r' if k else ''
    h = '<tr>' + ''.join(f'<th{c(k)}>{x}</th>' for k, x in enumerate(head)) + '</tr>'
    b = ''.join(f'<tr{" class=" + hl[i] if i in hl else ""}>' + ''.join(f'<td{c(k)}>{x}</td>' for k, x in enumerate(r)) + '</tr>'
                for i, r in enumerate(rows))
    return f'<table class="bt{" sm" if small else ""}">{h}{b}</table>'


slides = [('title', '', '''<div class="tblock">
<p class="tsmall">ACC250: Intro to Financial Accounting</p>
<p class="tbig">Why Accounting Matters</p>
<p class="tsub">Same economic substance, different accounting numbers</p>
<p class="tauth">Jaeyoon Yu, Ph.D.<br>Central Michigan University</p>
</div>''')]

slides.append(('', 'Same Economics, Different Numbers', UL(
    '<b>Economic substance</b>: what really happened (cash paid, goods sold, customers who will not pay).',
    '<b>Accounting numbers</b> = economic substance + <b>methods</b> and <b>estimates</b> chosen by managers.',
    'Two firms with the <span class="hl">same</span> business can report <span class="hl">different</span> net income, assets and EPS.')
    + '<p class="lead"><b>Today: four examples from this semester</b></p>'
    + OL('Inventory cost flow: FIFO vs. LIFO (Ch7)', 'Bad debt estimates (Ch8)', 'Depreciation method (Ch9)', 'EPS and stock buybacks (Ch11)')
    + '<p class="note">All examples use made-up numbers.</p>'))

slides.append(('', '1. Inventory Cost Flow: FIFO vs. LIFO',
    EX('Firm A and Firm B have the same inventory: Beg. Inv. 10 units @ $7; purchases 30 units @ $8 and 10 units @ $10. '
       'Each sells 35 units at $20 and has $320 of other expenses. A uses <b>FIFO</b>; B uses <b>LIFO</b>.')
    + TB(['', 'Firm A: FIFO', 'Firm B: LIFO'],
         [['Sales Rev', '$700', '$700'], ['CGS', '(270)', '(300)'], ['Gross profit', '430', '400'],
          ['Other expenses', '(320)', '(320)'], ['Net income', '$110', '$80'], ['Ending inventory (B/S)', '$140', '$110']],
         hl={4: 'yel', 5: 'pink'})
    + UL('Same units bought, same units sold, same cash: only the <b>cost flow assumption</b> differs.',
         'Prices rising &rarr; LIFO puts the newest, most expensive units in CGS &rarr; lower net income.')))

slides.append(('', '2. Bad Debt Estimates: Recording BDE',
    EX('Firm A and Firm B each make $100,000 of credit sales in Year 1 to the same kind of customers. '
       'At Dec 31, A estimates <b>2%</b> of credit sales will be uncollectible; B estimates <b>5%</b>.')
    + JE(('A, Dec 31:', [('BDE (+E)', '2,000', None), ('ADA (+xA, ' + M + 'A)', None, '2,000')]),
         ('B, Dec 31:', [('BDE (+E)', '5,000', None), ('ADA (+xA, ' + M + 'A)', None, '5,000')]))
    + UL('Same sales, same customers: only the <b>estimate</b> differs.',
         'Both estimates can be reasonable: nobody knows yet who will not pay.')))

slides.append(('', '2. Bad Debt Estimates: Effect on the Statements',
    '<p class="lead">Assume other expenses of $90,000 and $40,000 still uncollected at Dec 31 (no write-offs yet).</p>'
    + TB(['Income statement, Year 1', 'Firm A (2%)', 'Firm B (5%)'],
         [['Sales Rev', '$100,000', '$100,000'], ['BDE', '(2,000)', '(5,000)'], ['Other expenses', '(90,000)', '(90,000)'],
          ['Net income', '$8,000', '$5,000']], hl={3: 'yel'})
    + TB(['Balance sheet, Dec 31', 'Firm A (2%)', 'Firm B (5%)'],
         [['Gross A/R', '$40,000', '$40,000'], ['Less: ADA', '(2,000)', '(5,000)'], ['Net A/R', '$38,000', '$35,000']], hl={2: 'pink'})
    + UL('A 3-point change in one estimate makes Firm A&rsquo;s net income <b>60% higher</b>.')))

slides.append(('', '3. Depreciation Method: SLM vs. DDM',
    EX('Firm A and Firm B each buy the same equipment on Jan 1: cost $40K, residual value $4K, useful life 4 years. '
       'Each earns $30K a year before depreciation. A uses <b>SLM</b>; B uses <b>DDM</b>.')
    + TB(['Year', 'A: DepExp', 'B: DepExp', 'A: Net income', 'B: Net income'],
         [['1', '$9,000', '$20,000', '$21,000', '$10,000'],
          ['2', '9,000', '10,000', '21,000', '20,000'],
          ['3', '9,000', '5,000', '21,000', '25,000'],
          ['4', '9,000', '1,000', '21,000', '29,000'],
          ['Total', '$36,000', '$36,000', '$84,000', '$84,000']], hl={0: 'pink', 4: 'yel'})
    + UL('Year 1: Firm A looks <b>twice</b> as profitable. Same equipment, same $40K of cash paid.',
         'Over 4 years the totals are the <span class="hl">same</span>: only the <b>timing</b> differs.')))

slides.append(('', '4. EPS and Stock Buybacks',
    EX('Net income is $100K in both Year 1 and Year 2. The firm has 50K shares outstanding and, on Jan 1 of Year 2, '
       'buys back 10K shares at $20 per share.')
    + JE(('Jan 1:', [('Treasury Stock (+xSE, ' + M + 'SE)', '200K', None), ('Cash (' + M + 'A)', None, '200K')]))
    + TB(['', 'Year 1', 'Year 2', 'Change'],
         [['Net income', '$100K', '$100K', '0%'], ['Average shares outstanding', '50K', '40K', M + '20%'],
          ['EPS', '$2.00', '$2.50', '+25%']], hl={2: 'yel'})
    + UL('EPS grew 25%, but the business earned the <span class="hl">same</span> net income.')))

slides.append(('', 'How to Read Accounting Numbers', OL(
    '<b>Find the methods and estimates.</b> The notes (&ldquo;Summary of significant accounting policies&rdquo;) tell you which ones the firm uses.',
    '<b>Compare like with like.</b> Before comparing two firms, check that they use the same methods, or adjust.',
    '<b>Check the cash.</b> The inventory method, the depreciation method and the BDE estimate do not change the cash paid or collected.',
    '<b>Look behind per-share numbers.</b> Is EPS growing because net income grew, or because shares shrank?')
    + '<p class="lead">Accounting numbers are where the analysis <b>starts</b>, not where it ends.</p>'))

slides.append(('', 'Questions', OL(
    'Firm A (SLM) reports higher Year 1 net income than Firm B (DDM). Is Firm A the better business? Why or why not?',
    'A manager is $3,000 short of a bonus target. Which estimate could the manager change? What would happen to Net A/R?',
    'A CEO says, &ldquo;EPS grew 25% this year.&rdquo; What two questions would you ask before you are impressed?')))

N = len(slides)
secs = []
for k, (kind, title, body) in enumerate(slides, 1):
    head = '' if kind == 'title' else f'<div class="ft">{title}</div>'
    secs.append(f'''<section class="s{' title' if kind else ''}">
{head}<div class="body">{body}</div>
<div class="foot"><span class="f1">{FOOT_L}</span><span class="f2">{FOOT_M}</span><span class="f3">{k} / {N}</span></div>
</section>''')

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Why Accounting Matters</title>
<style>{CSS}</style>
</head>
<body>
<div id="stage">
{chr(10).join(secs)}
</div>
<script>{JS}</script>
</body>
</html>
'''
out = os.path.join(ROOT, 'assets', 'ACC250', 'Why-Accounting-Matters.html')
open(out, 'w').write(html)
print('wrote', out, N, 'slides')
