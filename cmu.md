---
layout: page
title: "CMU"
---

{% raw %}
<style>
.cmu { --accent: #1a7a5e; --line: rgba(128,128,128,.28); --muted: #5c6863; }
@media (prefers-color-scheme: dark) { .cmu { --accent: #53c79e; --muted: #96a29b; } }
.cmu .lead { margin: 0 0 12px; color: var(--muted); }
.cmu h4 { font-family: Charter, "Bitstream Charter", Cambria, Georgia, serif; margin: 18px 0 8px; }
.cmu .row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding: 6px 0;
  border-bottom: 1px solid var(--line); }
.cmu .lbl { width: 140px; font-size: 11px; letter-spacing: .02em;
  color: var(--muted); font-weight: 600; }
.cmu a { border: 1px solid var(--line); border-radius: 999px; padding: 2px 11px; font-size: 13px;
  text-decoration: none; color: inherit; }
.cmu a:hover { border-color: var(--accent); color: var(--accent); }
.cmu .note { flex-basis: 100%; padding-left: 146px; font-size: 12px; color: var(--muted); }
@media (max-width: 600px) { .cmu .lbl { width: 100%; } .cmu .note { padding-left: 0; } }

.cal27 { --off:#e4e4e8; --offt:#6b6b76; --exam:#1a7a5e; --due:#d9822b; --key:#2a78d6; }
@media (prefers-color-scheme: dark) { .cal27 { --off:#3a3a42; --offt:#b6b6c0; --exam:#53c79e; --due:#f0a55a; --key:#6aa8ee; } }
.cal27 .stats { display:flex; flex-wrap:wrap; gap:6px 18px; font-size:13px; color:var(--muted); margin:0 0 10px; }
.cal27 .stats b { color:var(--accent); font-size:16px; }
.cal27 .months { display:grid; grid-template-columns:repeat(auto-fill, minmax(125px, 1fr)); gap:12px; }
.cal27 .mt { font-weight:600; font-size:13px; margin-bottom:4px; }
.cal27 .mg { display:grid; grid-template-columns:repeat(7, 1fr); gap:2px; font-size:11px; text-align:center; font-variant-numeric:tabular-nums; }
.cal27 .mg span { padding:3px 0; border-radius:5px; }
.cal27 .mg .wd { color:var(--muted); font-size:10px; }
.cal27 .mg .off { background:var(--off); color:var(--offt); text-decoration:line-through; }
.cal27 .mg .exam { background:var(--exam); color:#fff; font-weight:700; }
.cal27 .mg .due { box-shadow:inset 0 0 0 1.5px var(--due); color:var(--due); font-weight:700; }
.cal27 .mg .key { background:var(--key); color:#fff; font-weight:700; }
.cal27 .legend { display:flex; flex-wrap:wrap; gap:6px 16px; font-size:12px; color:var(--muted); margin:10px 0 6px; }
.cal27 .legend i { display:inline-block; width:12px; height:12px; border-radius:3px; vertical-align:-2px; margin-right:5px; }
.cal27 .legend i.off, .cal27 .dot.off { background:var(--off); } .cal27 .legend i.exam, .cal27 .dot.exam { background:var(--exam); }
.cal27 .legend i.key, .cal27 .dot.key { background:var(--key); } .cal27 .legend i.due, .cal27 .dot.due { box-shadow:inset 0 0 0 2px var(--due); }
.cal27 .kd { list-style:none; margin:8px 0 14px; padding:0; font-size:14px; }
.cal27 .kd li { display:grid; grid-template-columns:14px 80px 64px 1fr; gap:6px; align-items:center; padding:4px 0; border-bottom:1px solid var(--line); }
.cal27 .dot { width:10px; height:10px; border-radius:50%; background:transparent; }
.cal27 .kd .dt { font-variant-numeric:tabular-nums; }
.cal27 .kd .dw { color:var(--muted); font-size:12px; }
.cal27 .exams { display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:14px; }
.cal27 table.ex { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
.cal27 table.ex th { text-align:left; font-size:10px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); border-bottom:1px solid var(--line); padding:4px 6px; }
.cal27 table.ex td { padding:3px 6px; border-bottom:1px solid var(--line); }
.cal27 .note { padding-left:0; font-size:12px; color:var(--muted); margin:10px 0 0; line-height:1.5; }
.cal27 .note a { margin-left:4px; }
@media (max-width: 600px) { .cal27 .kd li { grid-template-columns:14px 70px 1fr; } .cal27 .kd .dw { display:none; } }
</style>

<div class="cmu">
  <p class="lead">Resources for CMU faculty</p>
  <div class="row"><span class="lbl">Everyday</span>
    <a href="https://www.cmich.edu/centrallink" title="Single sign-on portal" target="_blank" rel="noopener">CentralLink</a>
    <a href="https://mail.cmich.edu/" title="University email" target="_blank" rel="noopener">Mail</a>
    <a href="mailto:spambusters@cmich.edu" title="Forward spam or phishing to spambusters@cmich.edu">Report Spam</a>
    <a href="https://www.cmich.edu/offices-departments/registrars-office/calendars/academic-calendar" title="Term dates, breaks, and deadlines" target="_blank" rel="noopener">Academic Calendar</a>
    <a href="https://centralmichigan-my.sharepoint.com" title="OneDrive / SharePoint files" target="_blank" rel="noopener">SharePoint</a>
  </div>
  <div class="row"><span class="lbl">Teaching</span>
    <a href="https://blackboard.cmich.edu/" title="Course sites" target="_blank" rel="noopener">Blackboard</a>
    <a href="https://help.anthology.com/blackboard/instructor/en/assessments/questions/reuse-questions/upload-or-import-questions.html" title="File format for uploading test questions" target="_blank" rel="noopener">Bb Question Import</a>
    <a href="https://connect.edu.mheducation.com/instructor/courses" title="McGraw Hill Connect instructor courses" target="_blank" rel="noopener">Connect</a>
    <a href="https://classlist.apps.cmich.edu/" title="Enrolled students by section" target="_blank" rel="noopener">Class List</a>
    <a href="https://webgrades.apps.cmich.edu/" title="Submit final grades; after submission, Change Grades" target="_blank" rel="noopener">Web Grades</a>
    <a href="https://courseregistration.apps.cmich.edu/?academicTerm=2027500&amp;departments=ACC" title="ACC sections, term 2027500" target="_blank" rel="noopener">Course Registration (ACC)</a>
  </div>
  <div class="row"><span class="lbl">Pay &amp; Benefits</span>
    <a href="https://www.cmich.edu/offices-departments/finance-administrative-services/financial-services-reporting/payroll" title="Pay dates, direct deposit, tax forms" target="_blank" rel="noopener">Payroll</a>
    <a href="https://hr.apps.cmich.edu/w2" title="Annual W-2 forms" target="_blank" rel="noopener">W-2</a>
    <a href="https://hr.apps.cmich.edu/compensation/" title="Total compensation statement" target="_blank" rel="noopener">TotalComp</a>
    <a href="https://benefits.apps.cmich.edu/SecurityPin.aspx" title="Benefits portal (security PIN)" target="_blank" rel="noopener">Benefits Enrollment</a>
    <a href="https://cmich.teamdynamix.com/TDClient/664/Portal/Requests/Service/22453/Health-Savings-Account-HSA-Enrollment-Change/Request" title="Enroll in or change automatic HSA contributions (from salary or a personal bank account)" target="_blank" rel="noopener">HSA Contributions</a>
    <a href="https://healthequity.com/" title="HealthEquity: HSA balance and transactions" target="_blank" rel="noopener">HSA Balance</a>
    <a href="https://www.tiaa.org/public/tcm/cmich" title="TIAA: CMU retirement plans (403(b), 457(b))" target="_blank" rel="noopener">TIAA</a>
    <a href="https://www.cmich.edu/offices-departments/faculty-personnel-services/faculty-benefits" title="Faculty benefits overview" target="_blank" rel="noopener">Faculty Benefits</a>
    <span class="note">HSA, 403(b), and 457(b) limits all reset each calendar year (Jan–Dec).</span>
  </div>
  <div class="row"><span class="lbl">Health Insurance</span>
    <a href="https://www.cmich.edu/docs/default-source/finance-and-administrative-services-division/human-resources/benefits/open-enrollment/2026-messa-plan-comparison-grid.pdf" title="2026 MESSA plan comparison grid (PDF)" target="_blank" rel="noopener">2026 Plan Comparison</a>
    <a href="https://www.cmich.edu/docs/default-source/finance-and-administrative-services-division/human-resources/benefits/health-plans/messa-abc-plan-1-summary.pdf" title="MESSA ABC Plan 1 summary (PDF)" target="_blank" rel="noopener">ABC Plan 1</a>
    <a href="https://www.cmich.edu/docs/default-source/finance-and-administrative-services-division/human-resources/benefits/health-plans/messa-abc-plan-2-summary.pdf" title="MESSA ABC Plan 2 summary (PDF)" target="_blank" rel="noopener">ABC Plan 2</a>
    <a href="https://www.cmich.edu/docs/default-source/finance-and-administrative-services-division/human-resources/benefits/health-plans/messa-choices-300-600-plan-summary.pdf" title="MESSA Choices $300/$600 plan summary (PDF)" target="_blank" rel="noopener">Choices 300/600</a>
    <a href="https://www.cmich.edu/about/human-resources/benefits-and-wellness/health-and-insurance-benefits/dental-plans" title="CMU dental plans" target="_blank" rel="noopener">Dental Plans</a>
    <a href="https://www.cmich.edu/docs/default-source/finance-and-administrative-services-division/human-resources/benefits/health-plans/dental-plan-comparison.pdf" title="Dental plan comparison (PDF)" target="_blank" rel="noopener">Dental Comparison</a>
    <a href="https://www.messa.org/FindCare" title="MESSA Find Care: in-network doctors, hospitals, and urgent care" target="_blank" rel="noopener">Find Care</a>
  </div>
  <div class="row"><span class="lbl">Expenses</span>
    <a href="https://www.cmich.edu/offices-departments/finance-administrative-services/financial-services-reporting/travel-business-expenses" title="Travel policy and reimbursement" target="_blank" rel="noopener">Travel &amp; Expenses</a>
    <a href="https://www.cmich.edu/offices-departments/finance-administrative-services/financial-services-reporting/travel-business-expenses/mileage-reimbursement#Official-CMU-mileage-chart" title="Official CMU mileage chart" target="_blank" rel="noopener">Mileage</a>
  </div>
  <div class="row"><span class="lbl">Faculty</span>
    <a href="https://www.cmich.edu/offices-departments/faculty-personnel-services/collective-bargaining-agreements-union-information" title="Faculty contracts and union information" target="_blank" rel="noopener">Bargaining Agreements</a>
    <a href="https://www.cmich.edu/offices-departments/academic-senate" title="Senate meetings and committees" target="_blank" rel="noopener">Academic Senate</a>
    <a href="https://www.cmich.edu/offices-departments/general-counsel/administrative-policies-procedures-and-guidelines" title="Administrative policies, procedures, and guidelines (General Counsel)" target="_blank" rel="noopener">Policies</a>
    <a href="https://www.cmich.edu/offices-departments/general-counsel/administrative-policies-procedures-and-guidelines/chapter-4/4-14-cmu-s-responsibility-for-immigration-expenses" title="Policy 4-14: CMU's responsibility for immigration expenses" target="_blank" rel="noopener">Immigration Expenses</a>
  </div>

  <h4>Journals</h4>
  <div class="row"><span class="lbl">Accounting · Top</span>
    <a href="https://publications.aaahq.org/accounting-review" title="The Accounting Review" target="_blank" rel="noopener">TAR</a>
    <a href="https://onlinelibrary.wiley.com/journal/1475679x" title="Journal of Accounting Research" target="_blank" rel="noopener">JAR</a>
    <a href="https://www.sciencedirect.com/journal/journal-of-accounting-and-economics" title="Journal of Accounting and Economics" target="_blank" rel="noopener">JAE</a>
    <a href="https://link.springer.com/journal/11142" title="Review of Accounting Studies" target="_blank" rel="noopener">RAST</a>
    <a href="https://onlinelibrary.wiley.com/journal/19113846" title="Contemporary Accounting Research" target="_blank" rel="noopener">CAR</a>
  </div>
  <div class="row"><span class="lbl">Accounting · Other</span>
    <a href="https://publications.aaahq.org/ajpt" title="Auditing: A Journal of Practice &amp; Theory" target="_blank" rel="noopener">AJPT</a>
    <a href="https://publications.aaahq.org/accounting-horizons" title="Accounting Horizons" target="_blank" rel="noopener">AH</a>
    <a href="https://publications.aaahq.org/jfr" title="Journal of Financial Reporting" target="_blank" rel="noopener">JFR</a>
    <a href="https://publications.aaahq.org/jis" title="Journal of Information Systems" target="_blank" rel="noopener">JIS</a>
    <a href="https://www.sciencedirect.com/journal/journal-of-accounting-and-public-policy" title="Journal of Accounting and Public Policy" target="_blank" rel="noopener">JAPP</a>
    <a href="https://www.tandfonline.com/journals/rear20" title="European Accounting Review" target="_blank" rel="noopener">EAR</a>
    <a href="https://www.tandfonline.com/journals/rabr20" title="Accounting and Business Research" target="_blank" rel="noopener">ABR</a>
  </div>
  <div class="row"><span class="lbl">Finance · Mgmt</span>
    <a href="https://onlinelibrary.wiley.com/journal/15406261" title="Journal of Finance" target="_blank" rel="noopener">JF</a>
    <a href="https://www.sciencedirect.com/journal/journal-of-financial-economics" title="Journal of Financial Economics" target="_blank" rel="noopener">JFE</a>
    <a href="https://academic.oup.com/rfs" title="Review of Financial Studies" target="_blank" rel="noopener">RFS</a>
    <a href="https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis" title="Journal of Financial and Quantitative Analysis" target="_blank" rel="noopener">JFQA</a>
    <a href="https://pubsonline.informs.org/journal/mnsc" title="Management Science" target="_blank" rel="noopener">MS</a>
  </div>

  <h4>Spring 2027 · Teaching Calendar</h4>
  <div class="cal27">
    <div class="stats"><span><b>29</b> MW meetings</span><span><b>29</b> TR meetings</span><span><b>43</b> MWF meetings</span><span>Jan 11 – May 1</span></div>
    <div class="months">
    <div class="mo"><div class="mt">January</div><div class="mg"><span class="wd">S</span><span class="wd">M</span><span class="wd">T</span><span class="wd">W</span><span class="wd">T</span><span class="wd">F</span><span class="wd">S</span><span></span><span></span><span></span><span></span><span></span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span><span>10</span><span class="key">11</span><span>12</span><span>13</span><span>14</span><span>15</span><span>16</span><span class="due">17</span><span class="off">18</span><span>19</span><span>20</span><span>21</span><span>22</span><span>23</span><span>24</span><span>25</span><span>26</span><span>27</span><span>28</span><span>29</span><span>30</span><span>31</span></div></div>
    <div class="mo"><div class="mt">February</div><div class="mg"><span class="wd">S</span><span class="wd">M</span><span class="wd">T</span><span class="wd">W</span><span class="wd">T</span><span class="wd">F</span><span class="wd">S</span><span></span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span><span>10</span><span>11</span><span>12</span><span>13</span><span>14</span><span>15</span><span>16</span><span>17</span><span>18</span><span>19</span><span>20</span><span>21</span><span>22</span><span>23</span><span>24</span><span>25</span><span>26</span><span>27</span><span>28</span></div></div>
    <div class="mo"><div class="mt">March</div><div class="mg"><span class="wd">S</span><span class="wd">M</span><span class="wd">T</span><span class="wd">W</span><span class="wd">T</span><span class="wd">F</span><span class="wd">S</span><span></span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span class="off">8</span><span class="off">9</span><span class="off">10</span><span class="off">11</span><span class="off">12</span><span>13</span><span>14</span><span>15</span><span>16</span><span>17</span><span>18</span><span>19</span><span>20</span><span>21</span><span>22</span><span>23</span><span>24</span><span>25</span><span>26</span><span>27</span><span class="due">28</span><span>29</span><span>30</span><span>31</span></div></div>
    <div class="mo"><div class="mt">April</div><div class="mg"><span class="wd">S</span><span class="wd">M</span><span class="wd">T</span><span class="wd">W</span><span class="wd">T</span><span class="wd">F</span><span class="wd">S</span><span></span><span></span><span></span><span></span><span class="off">1</span><span class="off">2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span><span>10</span><span>11</span><span>12</span><span>13</span><span>14</span><span>15</span><span>16</span><span>17</span><span>18</span><span>19</span><span>20</span><span>21</span><span>22</span><span>23</span><span>24</span><span>25</span><span>26</span><span>27</span><span>28</span><span>29</span><span>30</span></div></div>
    <div class="mo"><div class="mt">May</div><div class="mg"><span class="wd">S</span><span class="wd">M</span><span class="wd">T</span><span class="wd">W</span><span class="wd">T</span><span class="wd">F</span><span class="wd">S</span><span></span><span></span><span></span><span></span><span></span><span></span><span class="key">1</span><span>2</span><span class="exam">3</span><span class="exam">4</span><span class="exam">5</span><span class="exam">6</span><span class="exam">7</span><span>8</span><span>9</span><span>10</span><span>11</span><span class="due">12</span><span>13</span><span>14</span><span>15</span><span>16</span><span>17</span><span>18</span><span>19</span><span>20</span><span>21</span><span>22</span><span>23</span><span>24</span><span>25</span><span>26</span><span>27</span><span>28</span><span>29</span><span>30</span><span>31</span></div></div>
    </div>
    <div class="legend"><span><i class="key"></i>Classes begin / end</span><span><i class="off"></i>No classes</span><span><i class="exam"></i>Exam week</span><span><i class="due"></i>Deadline</span></div>
    <ul class="kd">
      <li><span class="dot key"></span><b class="dt">Jan 11</b><span class="dw">Mon</span><span>Classes begin</span></li>
      <li><span class="dot due"></span><b class="dt">Jan 17</b><span class="dw">Sun</span><span>Drop/add ends (11:59 p.m.)</span></li>
      <li><span class="dot off"></span><b class="dt">Jan 18</b><span class="dw">Mon</span><span>MLK Day: no classes</span></li>
      <li><span class="dot due"></span><b class="dt">Jan 22</b><span class="dw">Fri</span><span>Start reporting non-participating students</span></li>
      <li><span class="dot off"></span><b class="dt">Mar 6–14</b><span class="dw">Sat–Sun</span><span>Spring Break: no classes (resume Mon, Mar 15)</span></li>
      <li><span class="dot due"></span><b class="dt">Mar 28</b><span class="dw">Sun</span><span>Withdrawal deadline, 16-week courses</span></li>
      <li><span class="dot off"></span><b class="dt">Apr 1–2</b><span class="dw">Thu–Fri</span><span>Gentle Break: no classes</span></li>
      <li><span class="dot key"></span><b class="dt">May 1</b><span class="dw">Sat</span><span>Classes end</span></li>
      <li><span class="dot exam"></span><b class="dt">May 3–7</b><span class="dw">Mon–Fri</span><span>Exam week</span></li>
      <li><span class="dot "></span><b class="dt">May 7–9</b><span class="dw">Fri–Sun</span><span>Commencement weekend</span></li>
      <li><span class="dot due"></span><b class="dt">May 12</b><span class="dw">Wed</span><span><b>Grades due (11:59 p.m.)</b></span></li>
    </ul>
    <div class="exams">
      <table class="ex"><thead><tr><th>MWF / MW starts</th><th>Exam day</th><th>Time</th></tr></thead><tbody><tr><td>8:00 a.m.</td><td>Wed, May 5</td><td>8:00–9:50</td></tr><tr><td>9:00</td><td>Mon, May 3</td><td>8:00–9:50</td></tr><tr><td>10:00</td><td>Mon, May 3</td><td>10:00–11:50</td></tr><tr><td>11:00</td><td>Wed, May 5</td><td>10:00–11:50</td></tr><tr><td>12:00 noon</td><td>Mon, May 3</td><td>12:00–1:50</td></tr><tr><td>1:00 p.m.</td><td>Wed, May 5</td><td>12:00–1:50</td></tr><tr><td>2:00</td><td>Mon, May 3</td><td>2:00–3:50</td></tr><tr><td>3:00</td><td>Wed, May 5</td><td>2:00–3:50</td></tr></tbody></table>
      <table class="ex"><thead><tr><th>TR starts</th><th>Exam day</th><th>Time</th></tr></thead><tbody><tr><td>8:00 a.m.</td><td>Tue, May 4</td><td>8:00–9:50</td></tr><tr><td>9:00</td><td>Tue, May 4</td><td>10:00–11:50</td></tr><tr><td>10:00</td><td>Fri, May 7</td><td>8:00–9:50</td></tr><tr><td>11:00</td><td>Thu, May 6</td><td>10:00–11:50</td></tr><tr><td>12:00 noon</td><td>Thu, May 6</td><td>12:00–1:50</td></tr><tr><td>1:00 p.m.</td><td>Fri, May 7</td><td>10:00–11:50</td></tr><tr><td>2:00</td><td>Tue, May 4</td><td>2:00–3:50</td></tr><tr><td>3:00</td><td>Thu, May 6</td><td>2:00–3:50</td></tr></tbody></table>
    </div>
    <p class="note">Classes starting on the half hour take the exam of the hour before (e.g., 12:30 MW → Mon, May 3, 12:00–1:50). Evening classes (4:00–6:00 p.m.) meet at their regular time; 6:30–7:00 p.m. starts take 7:00–8:50 p.m. Source: <a href="https://www.cmich.edu/offices-departments/registrars-office/calendars/academic-calendar" target="_blank" rel="noopener">Academic Calendar</a> <a href="https://www.cmich.edu/offices-departments/registrars-office/calendars/final-exam-schedule" target="_blank" rel="noopener">Final Exam Schedule</a></p>
  </div>
</div>
{% endraw %}
