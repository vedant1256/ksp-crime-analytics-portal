# KSP Crime Analytics & Intelligence Portal — Enhanced Prototype

A working prototype for **"Intelligent Conversational AI for KSP Crime Database"**,
covering all 10 points of the challenge's expected solution framework.

## How to run

```bash
pip install flask flask_sqlalchemy pandas numpy
python app.py
```

Open `http://localhost:5000`. The database (`instance/ksp_portal.db`) and demo
officer accounts are created automatically on first run.

## Demo credentials (five roles, for RBAC demo)

| Badge     | Password     | Role         |
|-----------|--------------|--------------|
| KSP101    | admin123     | Investigator |
| KSP202    | analyst123   | Analyst      |
| KSP303    | super123     | Supervisor   |
| KSP404    | policy123    | Policymaker  |
| KSPADMIN  | sysadmin123  | Admin        |

Each role sees a different set of sidebar modules — this is the "Secure Role-Based
Access & Governance" requirement in action. Log in as `KSPADMIN` to see every
module plus the System Administration Console.

## What's covered, and where

1. **Conversational Crime Intelligence Interface** — `dashboard/chatbot`
   Rule-based NLU engine (`nlu_engine.py`) does intent classification + entity
   extraction (FIR numbers, accused/victim names, districts) over a cross-linked
   synthetic CaseMaster dataset (`crime_data.py`). Supports **context-aware
   follow-ups** ("who is the accused in FIR X" → "who is the victim" resolves
   without repeating the FIR number), English/Hindi/Marathi/Kannada, voice
   input & output (Web Speech API), and PDF export of the conversation.
2. **Criminal Network & Relationship Analysis** — `dashboard/network`
   Interactive vis-network graph of accused-to-accused associations and
   accused-to-financial-entity links, built from shared FIRs and known associates.
3. **Crime Pattern & Trend Analytics** — `dashboard/heatmap`, `dashboard/analytics`,
   `dashboard/graphical-analysis` (original modules, retained).
4. **Sociological Crime Insights** — `dashboard/sociological-insights` (retained,
   age/gender/income crosstabs).
5. **Criminology-Based Offender Profiling** — `dashboard/offender-profiling`
   Risk-scored offender cards with behavioral tags, prior-case history, and
   associate networks.
6. **Investigator Decision Support** — `dashboard/decision-support`
   Auto-generated case summaries, investigation timelines, similar-case matching
   (by crime type / MO / shared accused), and recommended investigative leads.
7. **Financial Crime & Transaction Link Analysis** — `dashboard/financial-analysis`
   (retained, now cross-referenced with accused profiles in the network graph).
8. **Crime Forecasting & Early Warning** — `dashboard/forecasting`
   Trend chart with next-month projection, predicted hotspots with confidence
   scores, and early-warning alert cards.
9. **Explainable AI & Transparent Analytics** — every chatbot answer shows a
   confidence score and an expandable **Evidence Trail** listing the exact
   records/fields the answer was derived from.
10. **Secure Role-Based Access & Governance** — 4-tier RBAC (Investigator /
    Analyst / Supervisor / Policymaker), enforced server-side on every route,
    plus a full audit log (`dashboard/audit-log`) recording every login, page
    view, and chatbot query with timestamp, officer, and role.

## New in this update (additive — nothing above was removed or changed)

- **Command Overview** (`dashboard/overview`, new "0." nav item) — a mission-control
  landing page with animated KPI tiles (total FIRs, open cases, high-risk offenders,
  active alerts, priority cases, districts tracked), quick-access links scoped to
  the officer's role, an early-warning ticker, predicted hotspots, top-risk
  offenders, and a live recent-activity feed.
- **Global Spotlight Search** — press **Ctrl+K** (or click the search bar in the
  top navbar) from any page to instantly search FIR numbers, accused, victims,
  and districts, with results linking straight into the relevant module.
  Backed by a new `/api/search` JSON endpoint.
- **Notification Bell** — top navbar now shows a live badge with the count of
  active early-warning alerts; click it for a dropdown preview without leaving
  the page.
- **Priority Case Flagging** — officers can star any case in Decision Support
  as a "Priority Case" (persisted in the database per case); flagged cases
  surface on the Command Overview and are marked with a star in the case list.
- **Toast Notifications** — flash messages (login welcome, access-denied
  warnings, priority-flag confirmations) now appear as animated toasts in the
  top-right corner instead of being silently dropped.
- **Visual polish** — gradient headers, hover-lift cards, glowing accents,
  smooth page fade-in transitions, custom scrollbars, and animated pulse
  indicators, applied consistently across the new modules and the shared
  navigation shell.

## Suggested demo flow for judges

1. Log in as **KSP101 (Investigator)** — show the chatbot: ask "dharwad crime",
   then "who is the accused in 104430006202600001", then just "who is the victim"
   to show context memory. Open the Evidence Trail on any answer. Export to PDF.
   Try the mic button.
2. Log out, log in as **KSP303 (Supervisor)** — now Network Analysis, Offender
   Profiling, Forecasting, Financial Analysis and Decision Support appear.
   Click through Network Analysis, click a red (high-risk) node.
   Open Decision Support, pick a FIR, show the auto-generated leads and similar
   cases.
3. Log in as **KSP404 (Policymaker)** — open Governance & Audit Log, show the
   RBAC matrix and the live audit trail of everything just demoed.

## Notes

All data (`crime_data.py`, `sociological_data.py`, `financial_data.py`) is
synthetic but internally consistent — the same accused names, FIR numbers, and
account IDs recur across the chatbot, network graph, offender profiling,
decision support, and financial modules so the demo feels like one connected
database rather than disconnected mock screens.

## Latest update — real multi-page website structure + Admin tier

The app previously dropped visitors straight into the login screen and every
authenticated page shared one dashboard shell, which read as a single-page app.
This update adds a proper public site and a 5th "Admin" clearance tier:

- **Public homepage** (`/`) — a real marketing-style landing page (hero, stats,
  an 11-module feature grid, an access-tier breakdown, and footer) shown to
  anyone not logged in. Logged-in visitors hitting `/` are redirected straight
  to their Command Overview.
- **System Administration Console** (`/admin`, Admin role only) — provision new
  officer accounts, promote/demote roles and ranks, reset passwords, and
  deactivate accounts, all backed by real database writes. Includes a
  registry-wide stats panel (officers by role, total audit events, total
  priority cases) and a recent-events feed.
- **Proper logout** — the sidebar power-off icon now hits `/logout`, which
  clears the session and logs the event, instead of just linking to `/login`.
- Login and registration pages now link back to the public homepage.
