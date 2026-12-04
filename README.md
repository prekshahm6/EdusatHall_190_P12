# P12 – Restaurant Complaint Tracker

A Flask + SQLite web application for structured restaurant-safety complaints. It validates complaint identifiers, classifies reports into five categories, routes each report to a district handler, and tracks resolution.

## Subject integration

- **BCS503 – Automata Theory and Computability:** DFA and equivalent regular-expression validation; deterministic five-category complaint classification.
- **BCS502 – Computer Networks:** explicit routing table, dispatch, handler availability and capacity, backup assignment, fallback, escalation and queue ordering.

## Technology

- Frontend: HTML, CSS, JavaScript, Chart.js
- Backend: Python, Flask
- Database: SQLite
- Tests: Python unittest

## Features

### Automata Theory
- Complaint ID format: `COMP-DDMMYYYY-ABC1234`
- Restaurant code: three uppercase letters followed by four digits.
- DFA and regex both validate each identifier; the app displays their results and DFA state trace.
- A separate calendar-date check rejects impossible dates.
- Exactly five categories: Hygiene, Adulteration, Mislabelling, Foreign-Object and Service.
- Deterministic conflict precedence: Adulteration > Foreign-Object > Hygiene > Mislabelling > Service.
- Unmatched descriptions remain unclassified for manual review.

### Computer Networks
- Routing table maps restaurant-code prefixes to zones, primary handlers and backups.
- Dispatch checks availability and capacity, then tries backup and (for Critical/High) supervisor escalation.
- Unknown prefixes go to a central correction queue.
- Critical reports can bypass handler capacity if an available handler exists.
- Waiting reports are processed by priority, submission time and report ID.
- Status flow: Pending → Assigned → In Progress → Resolved.
- Adulteration and Foreign-Object reports have a 48-hour SLA.

### Web dashboards
1. Complaint submission with live DFA/regex validation and classification preview.
2. User dashboard with report counts and ID search.
3. Handler dashboard with assignments, status controls, availability and capacity.
4. Routing management with routing table, handler load, backups, queue and dispatch audit.
5. Analytics with zone/category distribution, resolution status and SLA tracking.

## Routing assumptions / demo data

| Prefix | Zone | Primary | Backup |
|---|---|---|---|
| A–G | Zone-North | H1 Anita Rao | H2 Ravi Kumar |
| H–N | Zone-South | H2 Ravi Kumar | H1 Anita Rao |
| O–T | Zone-East | H3 Meera Nair | H4 Imran Shaikh |
| U–Y | Zone-West | H4 Imran Shaikh | H3 Meera Nair |
| Other (including Z) | Central correction queue | — | — |

H5 is the escalation supervisor. These handlers and mappings are seeded demonstration data.

## Run locally

Requires Python 3.9+.

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. SQLite database and demo handlers are initialized automatically. Chart.js is loaded from a CDN, so the analytics charts need an internet connection.

## Run automated tests

```bash
python test_logic.py
```

The 18 logic tests cover identifier validation, DFA/regex agreement, date validation, all five categories, conflicting patterns, unknown zones, handler availability and capacity, backup and escalation, priority override, queue ordering, duplicate rejection, SLA and status transitions.

## Project structure

```
app.py                 Flask routes and API
logic.py               DFA, regex, classification, routing and SQLite logic
complaints.db          SQLite database (created/used by the app)
test_logic.py          18 automated logic tests
requirements.txt       Python dependencies
templates/
  index.html           Web application interface
static/
  style.css            Responsive styling
  app.js               Frontend interactions and API integration
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/validate` | Validate complaint ID with DFA and regex |
| POST | `/api/classify` | Preview category and priority |
| POST | `/api/reports` | Submit a complaint |
| GET | `/api/reports` | List/search reports |
| PATCH | `/api/reports/<report_id>/status` | Update status |
| GET | `/api/handlers` | List handlers and workload |
| PATCH | `/api/handlers/<handler_id>` | Change availability/capacity |
| GET | `/api/routing` | Routing table, queue and decisions |
| GET | `/api/analytics` | Dashboard aggregates |
| POST | `/api/reset` | Reset demo database |

## Demo sequence

1. Enter an invalid ID and show the DFA rejection trace and regex result.
2. Enter a valid ID and show DFA/regex agreement.
3. Submit a hygiene complaint.
4. Submit a description such as “I found glass in my food” to show Critical priority and 48-hour SLA.
5. Open Routing Management and show the destination and assigned handler.
6. Mark a primary handler unavailable, then submit another report for its zone to demonstrate backup dispatch.
7. Use a valid ID with restaurant code `ZZZ0001` to demonstrate the central correction queue.
8. Update an assigned report through In Progress to Resolved, then open Analytics.

## Limitations

- Complaint classification is keyword-based, not machine learning.
- Handler names, capacities and zone mappings are sample data for demonstration.
- The date is interpreted as DDMMYYYY.
- An unavailable handler's existing assignments are not automatically reassigned; the availability rule applies to new dispatches.
