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

.cal27 { --off:#e6e6ea; --offt:#70707a; --exam:#b3261e; --due:#d9822b; --key:#2a78d6; --grad:#8e5bd6; --mw:#1a7a5e; --mwb:#e3f2ec; }
@media (prefers-color-scheme: dark) { .cal27 { --off:#3a3a42; --offt:#b6b6c0; --exam:#e5534b; --due:#f0a55a; --key:#6aa8ee; --grad:#b48ef0; --mw:#53c79e; --mwb:#1d3a31; } }
.cal27 .legend { display:flex; flex-wrap:wrap; gap:6px 16px; font-size:12px; color:var(--muted); margin:0 0 12px; }
.cal27 .legend i { display:inline-block; width:12px; height:12px; border-radius:3px; vertical-align:-2px; margin-right:5px; }
.cal27 .legend i.off { background:var(--off); } .cal27 .legend i.exam { background:var(--exam); }
.cal27 .legend i.key { background:var(--key); } .cal27 .legend i.grad { background:var(--grad); }
.cal27 .legend i.due { box-shadow:inset 0 0 0 2px var(--due); }
.cal27 .months { display:grid; grid-template-columns:repeat(auto-fill, minmax(340px, 1fr)); gap:20px 24px; }
.cal27 .mt { font-weight:700; font-size:15px; margin-bottom:6px; }
.cal27 .mg { display:grid; grid-template-columns:30px repeat(7, minmax(0, 1fr)); gap:3px; font-variant-numeric:tabular-nums; }
.cal27 .wd { font-size:10px; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); text-align:center; padding-bottom:2px; }
.cal27 .d { min-height:44px; border:1px solid var(--line); border-radius:6px; padding:3px 3px; display:flex; flex-direction:column; gap:1px; overflow:hidden; }
.cal27 .d.blank { border:0; }
.cal27 .wk { font-size:10px; font-weight:700; color:var(--muted); display:flex; align-items:center; justify-content:center; }
.cal27 .d.mw { background:var(--mwb); border-color:var(--mw); color:var(--mw); }
.cal27 .legend i.mw { background:var(--mwb); box-shadow:inset 0 0 0 1.5px var(--mw); }
.cal27 .d b { font-size:12px; font-weight:600; }
.cal27 .d i { font-style:normal; font-size:9.5px; line-height:1.15; font-weight:600; hyphens:manual; overflow-wrap:break-word; }
.cal27 .d.off { background:var(--off); color:var(--offt); border-color:transparent; }
.cal27 .d.key { background:var(--key); color:#fff; border-color:transparent; }
.cal27 .d.exam { background:var(--exam); color:#fff; border-color:transparent; }
.cal27 .d.grad { background:var(--grad); color:#fff; border-color:transparent; }
.cal27 .d.due { border:2px solid var(--due); color:var(--due); }
.cal27 .src { font-size:12px; color:var(--muted); margin:12px 0 0; }
.cal27 .src a { margin-left:4px; }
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
    <div class="legend"><span><i class="mw"></i>My class (Mon/Wed)</span><span><i class="key"></i>Classes begin / end</span><span><i class="off"></i>No classes</span><span><i class="due"></i>Deadline</span><span><i class="exam"></i>Final exams</span><span><i class="grad"></i>Commencement</span></div>
    <div class="months">
    <div class="mo"><div class="mt">January 2027</div><div class="mg"><span class="wd">Wk</span><span class="wd">Sun</span><span class="wd">Mon</span><span class="wd">Tue</span><span class="wd">Wed</span><span class="wd">Thu</span><span class="wd">Fri</span><span class="wd">Sat</span><span class="wk"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d"><b>1</b></span><span class="d"><b>2</b></span><span class="wk"></span><span class="d"><b>3</b></span><span class="d"><b>4</b></span><span class="d"><b>5</b></span><span class="d"><b>6</b></span><span class="d"><b>7</b></span><span class="d"><b>8</b></span><span class="d"><b>9</b></span><span class="wk">W1</span><span class="d"><b>10</b></span><span class="d key"><b>11</b><i>First day</i></span><span class="d"><b>12</b></span><span class="d mw"><b>13</b><i>Class</i></span><span class="d"><b>14</b></span><span class="d"><b>15</b></span><span class="d"><b>16</b></span><span class="wk">W2</span><span class="d due"><b>17</b><i>Drop/ add ends</i></span><span class="d off"><b>18</b><i>MLK Day</i></span><span class="d"><b>19</b></span><span class="d mw"><b>20</b><i>Class</i></span><span class="d"><b>21</b></span><span class="d"><b>22</b></span><span class="d"><b>23</b></span><span class="wk">W3</span><span class="d"><b>24</b></span><span class="d mw"><b>25</b><i>Class</i></span><span class="d"><b>26</b></span><span class="d mw"><b>27</b><i>Class</i></span><span class="d"><b>28</b></span><span class="d"><b>29</b></span><span class="d"><b>30</b></span><span class="wk">W4</span><span class="d"><b>31</b></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span></div></div>
    <div class="mo"><div class="mt">February 2027</div><div class="mg"><span class="wd">Wk</span><span class="wd">Sun</span><span class="wd">Mon</span><span class="wd">Tue</span><span class="wd">Wed</span><span class="wd">Thu</span><span class="wd">Fri</span><span class="wd">Sat</span><span class="wk">W4</span><span class="d blank"></span><span class="d mw"><b>1</b><i>Class</i></span><span class="d"><b>2</b></span><span class="d mw"><b>3</b><i>Class</i></span><span class="d"><b>4</b></span><span class="d"><b>5</b></span><span class="d"><b>6</b></span><span class="wk">W5</span><span class="d"><b>7</b></span><span class="d mw"><b>8</b><i>Class</i></span><span class="d"><b>9</b></span><span class="d mw"><b>10</b><i>Class</i></span><span class="d"><b>11</b></span><span class="d"><b>12</b></span><span class="d"><b>13</b></span><span class="wk">W6</span><span class="d"><b>14</b></span><span class="d mw"><b>15</b><i>Class</i></span><span class="d"><b>16</b></span><span class="d mw"><b>17</b><i>Class</i></span><span class="d"><b>18</b></span><span class="d"><b>19</b></span><span class="d"><b>20</b></span><span class="wk">W7</span><span class="d"><b>21</b></span><span class="d mw"><b>22</b><i>Class</i></span><span class="d"><b>23</b></span><span class="d mw"><b>24</b><i>Class</i></span><span class="d"><b>25</b></span><span class="d"><b>26</b></span><span class="d"><b>27</b></span><span class="wk">W8</span><span class="d"><b>28</b></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span></div></div>
    <div class="mo"><div class="mt">March 2027</div><div class="mg"><span class="wd">Wk</span><span class="wd">Sun</span><span class="wd">Mon</span><span class="wd">Tue</span><span class="wd">Wed</span><span class="wd">Thu</span><span class="wd">Fri</span><span class="wd">Sat</span><span class="wk">W8</span><span class="d blank"></span><span class="d mw"><b>1</b><i>Class</i></span><span class="d"><b>2</b></span><span class="d mw"><b>3</b><i>Class</i></span><span class="d"><b>4</b></span><span class="d"><b>5</b></span><span class="d off"><b>6</b></span><span class="wk">SB</span><span class="d off"><b>7</b></span><span class="d off"><b>8</b><i>Spring Break</i></span><span class="d off"><b>9</b></span><span class="d off"><b>10</b></span><span class="d off"><b>11</b></span><span class="d off"><b>12</b></span><span class="d off"><b>13</b></span><span class="wk">W9</span><span class="d off"><b>14</b></span><span class="d mw"><b>15</b><i>Class</i></span><span class="d"><b>16</b></span><span class="d mw"><b>17</b><i>Class</i></span><span class="d"><b>18</b></span><span class="d"><b>19</b></span><span class="d"><b>20</b></span><span class="wk">W10</span><span class="d"><b>21</b></span><span class="d mw"><b>22</b><i>Class</i></span><span class="d"><b>23</b></span><span class="d mw"><b>24</b><i>Class</i></span><span class="d"><b>25</b></span><span class="d"><b>26</b></span><span class="d"><b>27</b></span><span class="wk">W11</span><span class="d due"><b>28</b><i>Last day to W</i></span><span class="d mw"><b>29</b><i>Class</i></span><span class="d"><b>30</b></span><span class="d mw"><b>31</b><i>Class</i></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span></div></div>
    <div class="mo"><div class="mt">April 2027</div><div class="mg"><span class="wd">Wk</span><span class="wd">Sun</span><span class="wd">Mon</span><span class="wd">Tue</span><span class="wd">Wed</span><span class="wd">Thu</span><span class="wd">Fri</span><span class="wd">Sat</span><span class="wk">W11</span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d off"><b>1</b><i>Gentle Break</i></span><span class="d off"><b>2</b></span><span class="d"><b>3</b></span><span class="wk">W12</span><span class="d"><b>4</b></span><span class="d mw"><b>5</b><i>Class</i></span><span class="d"><b>6</b></span><span class="d mw"><b>7</b><i>Class</i></span><span class="d"><b>8</b></span><span class="d"><b>9</b></span><span class="d"><b>10</b></span><span class="wk">W13</span><span class="d"><b>11</b></span><span class="d mw"><b>12</b><i>Class</i></span><span class="d"><b>13</b></span><span class="d mw"><b>14</b><i>Class</i></span><span class="d"><b>15</b></span><span class="d"><b>16</b></span><span class="d"><b>17</b></span><span class="wk">W14</span><span class="d"><b>18</b></span><span class="d mw"><b>19</b><i>Class</i></span><span class="d"><b>20</b></span><span class="d mw"><b>21</b><i>Class</i></span><span class="d"><b>22</b></span><span class="d"><b>23</b></span><span class="d"><b>24</b></span><span class="wk">W15</span><span class="d"><b>25</b></span><span class="d mw"><b>26</b><i>Class</i></span><span class="d"><b>27</b></span><span class="d mw"><b>28</b><i>Class</i></span><span class="d"><b>29</b></span><span class="d"><b>30</b></span><span class="d blank"></span></div></div>
    <div class="mo"><div class="mt">May 2027</div><div class="mg"><span class="wd">Wk</span><span class="wd">Sun</span><span class="wd">Mon</span><span class="wd">Tue</span><span class="wd">Wed</span><span class="wd">Thu</span><span class="wd">Fri</span><span class="wd">Sat</span><span class="wk">W15</span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d key"><b>1</b><i>Last day</i></span><span class="wk">Final</span><span class="d"><b>2</b></span><span class="d exam"><b>3</b><i>Final exams</i></span><span class="d exam"><b>4</b></span><span class="d exam"><b>5</b></span><span class="d exam"><b>6</b></span><span class="d exam"><b>7</b></span><span class="d grad"><b>8</b><i>Com&shy;mence&shy;ment</i></span><span class="wk"></span><span class="d grad"><b>9</b></span><span class="d"><b>10</b></span><span class="d"><b>11</b></span><span class="d due"><b>12</b><i>Grades due</i></span><span class="d"><b>13</b></span><span class="d"><b>14</b></span><span class="d"><b>15</b></span><span class="wk"></span><span class="d"><b>16</b></span><span class="d"><b>17</b></span><span class="d"><b>18</b></span><span class="d"><b>19</b></span><span class="d"><b>20</b></span><span class="d"><b>21</b></span><span class="d"><b>22</b></span><span class="wk"></span><span class="d"><b>23</b></span><span class="d"><b>24</b></span><span class="d"><b>25</b></span><span class="d"><b>26</b></span><span class="d"><b>27</b></span><span class="d"><b>28</b></span><span class="d"><b>29</b></span><span class="wk"></span><span class="d"><b>30</b></span><span class="d"><b>31</b></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span><span class="d blank"></span></div></div>
    </div>
    <p class="src">Source: <a href="https://www.cmich.edu/offices-departments/registrars-office/calendars/academic-calendar" target="_blank" rel="noopener">Academic Calendar</a> <a href="https://www.cmich.edu/offices-departments/registrars-office/calendars/final-exam-schedule" target="_blank" rel="noopener">Final Exam Schedule</a></p>
  </div>
</div>
{% endraw %}
