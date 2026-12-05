# FINVISTA

**Multi-User Financial Transaction Intelligence & Spending Analytics Platform**

FINVISTA is a local-first Python analytics platform that ingests Indian bank and UPI statements (CSV and XLSX), normalizes unstructured transaction narratives, enforces SHA-256 deduplication, classifies records across 18 categories, detects recurring commitments and statistical spending anomalies, and presents interactive insights through a seven-page Streamlit dashboard.

[![Release](https://img.shields.io/badge/release-v1.1.1-22C7B8?style=flat-square)](https://github.com/chethanhs-tech/FINVISTA/releases)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.45%2B-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-3%20(WAL)-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Plotly](https://img.shields.io/badge/Plotly-5.24%2B-3F4F75?style=flat-square&logo=plotly&logoColor=white)](https://plotly.com/)
[![Tests](https://img.shields.io/badge/pytest-333%20passed-20C997?style=flat-square&logo=pytest&logoColor=white)](#running-automated-tests)

---

## Live Preview

![FINVISTA Executive Overview Dashboard](assets/screenshots/01-executive-overview.png)

*Executive Overview displaying live SQLite-backed KPI metrics, monthly income vs. expense trends, and category spending distribution in dark navy theme.*

---

## Project Overview

FINVISTA converts raw Indian bank and UPI exports into structured, queryable financial intelligence without external APIs or cloud dependencies. Every metric, chart, recurring group, and anomaly alert is computed directly from a local SQLite database (`database/finvista.db`) backed by a modular Python processing engine under `src/`.

The platform ships with synthetic demonstration datasets for three user profiles (`user_001`, `user_002`, and `user_003`) spanning October 2025 – September 2026 (`3,335` transactions), plus a complex multi-header Bank C sample file for interactive upload testing.

---

## Problem Statement

Personal bank and UPI statements exported as CSV or Excel files arrive with inconsistent column schemas and noisy, machine-generated narratives such as `PHONEPE*SWIGGY`, `UPI/621427/MCDONALDS/oksbi`, and `IMPS/P2A/971434/Vikas Jain`. Manual spreadsheet review has four persistent problems:

- **Inconsistent bank schemas:** Different institutions export separate `Debit`/`Credit` columns, `Withdrawal Amt`/`Deposit Amt` columns, or a single `Amount` column paired with a `Dr/Cr` indicator and multi-row account headers.
- **Unstructured merchant strings:** Payment gateways and UPI handles obscure the underlying merchant, preventing reliable merchant aggregation.
- **Double-counted transfers:** Person-to-person (P2P) UPI/IMPS transfers are mixed with real consumption expenses, distorting total spending and savings rates.
- **No automated monitoring:** Identifying duplicate statement uploads, recurring bills, and statistical spending outliers requires manual filtering.

FINVISTA addresses these issues deterministically through format fingerprinting, regex-based normalization and classification, source-aware SHA-256 deduplication, transfer isolation, and statistical recurrence/outlier detection.

---

## Key Capabilities

- **Multi-format CSV & XLSX ingestion:** Automatic format detection for Bank A, Bank B, Bank C (multi-row pre-header skipping), and generic tabular statements via `openpyxl` and `pandas`.
- **Flexible column mapping & row validation:** Canonical mapping for date, description, debit/credit or single amount + `Dr/Cr`, with row-level rejection reporting for invalid dates, zero/non-numeric amounts, and footer lines.
- **Merchant normalization & cleaning:** 185 priority-ordered regex rules normalize gateway prefixes (`PAYTM*`, `PHONEPE*`, `GPAY*`, `BHIM*`, `BHARATPE*`), UPI slash/dash formats, and order IDs while preserving `description_raw`.
- **18-category rule-based classification & manual overrides:** 99 ordered rules assign categories across 15 expense categories, 2 income categories (`Salary & Income`, `Refunds`), and `Transfers`; manual corrections set `is_manual_override = 1` and record an audit trail in `category_corrections`.
- **SHA-256 deduplication:** Deterministic `source_fingerprint` prevents intra-batch and cross-upload duplicates via a `UNIQUE` SQLite constraint.
- **Financial & transfer-aware analytics:** Computes income, expenses, net savings, savings rate, monthly cashflow, category percentages, top merchants, payment method splits, and month-over-month changes with `Transfers` excluded from income and expense totals.
- **Two-tier recurring payment detection:** Monthly-bucket consistency (`>= 3` distinct months, `CV <= 0.3`) and weekly-interval detection (`7–10` day median interval, `CV <= 0.5`), flagging only the minimum-amount transaction per month as `is_recurring = 1`.
- **Statistical anomaly detection:** Per-category IQR (`Q3 + 1.5 * IQR`), per-category Z-score (`Z >= 3.0`), and global IQR (excluding `is_recurring = 1`) with `high`/`medium`/`low` review priority and user acknowledgement.
- **Multi-user analytical views & CSV export:** Strict `WHERE user_id = ?` isolation across per-user pages, anonymized `User A`/`User B`/`User C` comparisons, and filtered UTF-8 CSV browser downloads.

---

## Application Screenshots

All screenshots below were captured directly from the live FINVISTA Streamlit server populated with synthetic demo data (`user_003`, `1440x810`).

| Page | Preview |
|---|---|
| **1. Executive Overview** | ![Executive Overview](assets/screenshots/01-executive-overview.png) |
| **2. Personal Analytics** | ![Personal Analytics](assets/screenshots/02-personal-analytics.png) |
| **3. Transaction Explorer** | ![Transaction Explorer](assets/screenshots/03-transaction-explorer.png) |
| **4. Recurring Payments** | ![Recurring Payments](assets/screenshots/04-recurring-payments.png) |
| **5. Anomaly Insights** | ![Anomaly Insights](assets/screenshots/05-anomaly-insights.png) |
| **6. Multi-User Insights** | ![Multi-User Insights](assets/screenshots/06-multiuser-insights.png) |
| **7. Data Management** | ![Data Management](assets/screenshots/07-data-management.png) |

---

## System Architecture

FINVISTA separates pure Python ingestion, analytics, and detection modules (`src/`) from the Streamlit presentation layer (`app.py` and `pages/`).

```mermaid
flowchart LR
    subgraph Input["Input Sources"]
        CSV["Bank CSV<br/>(Bank A / B / C / Generic)"]
        XLSX["Excel Statements<br/>(.xlsx / .xls)"]
        SAMPLE["Sample Datasets<br/>(data/sample/)"]
    end

    subgraph Pipeline["Processing Pipeline (src/)"]
        LOAD["loader.py<br/>File &amp; header parsing"]
        MAP["column_mapper.py<br/>Format detection &amp; mapping"]
        VAL["validator.py<br/>Date &amp; amount validation"]
        CLEAN["cleaner.py &amp; merchant_normalizer.py<br/>185 merchant rules"]
        DEDUP["deduplicator.py<br/>SHA-256 fingerprint"]
        CAT["categorizer.py &amp; manual_correction.py<br/>18 categories · override lock"]
    end

    subgraph Storage["Storage"]
        DB[("SQLite 3<br/>database/finvista.db<br/>9 tables · WAL · FK=ON")]
    end

    subgraph Engine["Analytics & Detection"]
        FIN["financial.py<br/>KPIs, monthly &amp; category math"]
        REC["recurring.py<br/>Monthly-bucket &amp; weekly tiers"]
        ANOM["anomaly.py<br/>IQR &amp; Z-score detection"]
        MU["multiuser.py<br/>Isolated &amp; aggregate views"]
    end

    subgraph UI["Presentation (Streamlit)"]
        APP["app.py<br/>st.navigation &amp; profile selector"]
        PAGES["7 Dashboard Pages<br/>Plotly charts · Dataframes · CSV export"]
    end

    CSV --> LOAD
    XLSX --> LOAD
    SAMPLE --> LOAD
    LOAD --> MAP --> VAL --> CLEAN --> DEDUP --> DB
    DB <--> CAT
    DB --> FIN
    DB --> REC
    DB --> ANOM
    DB --> MU
    FIN --> PAGES
    REC --> PAGES
    ANOM --> PAGES
    MU --> PAGES
    APP --> PAGES
```

For component responsibilities, concurrency pragmas, and design rationales, see [docs/architecture.md](docs/architecture.md).

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Programming Language** | ![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white) | Core backend modules, CLI verification, and dashboard runtime (tested on Python 3.9.6 & 3.13) |
| **Frontend & Dashboard** | ![Streamlit](https://img.shields.io/badge/Streamlit-1.45%2B-FF4B4B?style=flat-square&logo=streamlit&logoColor=white) | Seven-page interactive UI, `st.navigation`, file uploads, and browser CSV downloads |
| **Data Processing** | ![Pandas](https://img.shields.io/badge/Pandas-2.3%2B-150458?style=flat-square&logo=pandas&logoColor=white) ![openpyxl](https://img.shields.io/badge/openpyxl-3.1%2B-217346?style=flat-square) | Tabular CSV/XLSX loading, date parsing, and DataFrame aggregation |
| **Analytics** | ![NumPy](https://img.shields.io/badge/NumPy-1.26%2B-013243?style=flat-square&logo=numpy&logoColor=white) ![SciPy](https://img.shields.io/badge/SciPy-1.13%2B-8CAAE6?style=flat-square&logo=scipy&logoColor=white) | Percentile/IQR fences, coefficient of variation (CV), and Z-score statistics |
| **Database** | ![SQLite](https://img.shields.io/badge/SQLite-stdlib-003B57?style=flat-square&logo=sqlite&logoColor=white) | Local 9-table relational storage with foreign-key enforcement and WAL mode |
| **Visualization** | ![Plotly](https://img.shields.io/badge/Plotly-5.24%2B-3F4F75?style=flat-square&logo=plotly&logoColor=white) | Interactive bar, donut, histogram, and line-trend charts |
| **Testing** | ![Pytest](https://img.shields.io/badge/Pytest-8%2B-0A9EDC?style=flat-square&logo=pytest&logoColor=white) | 333 automated unit, integration, isolation, and regression tests |

---

## Data Processing Pipeline

1. **Load (`src/ingestion/loader.py`):** Decodes CSV (`utf-8-sig`, `utf-8`, `latin-1`, `cp1252`; comma/semicolon/tab/pipe) or XLSX/XLS bytes (`openpyxl`), skipping up to 20 pre-header metadata rows when present.
2. **Format Detection & Mapping (`src/ingestion/column_mapper.py`):** Classifies columns into `bank_a`, `bank_b`, `bank_c`, or `generic` profiles and validates required fields (`date`, `description`, amount columns).
3. **Validation (`src/ingestion/validator.py`):** Parses 10 date and 3 datetime formats into `YYYY-MM-DD`, strips currency symbols/commas, validates positive amounts and `DR`/`CR` flags, and isolates invalid rows with line-level error messages.
4. **Cleaning & Merchant Normalization (`src/cleaning/cleaner.py`, `merchant_normalizer.py`):** Infers payment method (`UPI`, `IMPS`, `NEFT`, `RTGS`, `POS`, `ATM`, `BBPS`, `CHEQUE`, etc.), cleans descriptions while retaining `description_raw`, and applies 185 merchant regex rules (leaving P2P transfers unassigned).
5. **Deduplication (`src/cleaning/deduplicator.py`):** Computes `SHA-256(user_id || file_name || date || description_raw.upper().strip() || round(amount, 2))` and removes intra-batch and previously persisted duplicates.
6. **Categorization & Intelligence (`src/categorization/categorizer.py`, `src/detection/`):** Assigns one of 18 categories (skipping rows with `is_manual_override = 1`), updates `recurring_payments` and `is_recurring`, and computes `anomaly_results` and `is_anomaly`.

---

## Database Architecture

FINVISTA stores all data locally in SQLite (`database/finvista.db`) across **9 relational tables** initialized idempotently by `initialize_database()` in `src/utils/database.py`:

| Table | Purpose |
|---|---|
| `users` | Registered local/demo user profiles (`user_id` PK, `is_synthetic` flag) |
| `categories` | 18 predefined categories seeded with `category_type` (`expense`, `income`, `transfer`, `other`) |
| `data_sources` | Uploaded file and sample source registry (`csv`, `xlsx`, `sample`, `synthetic`) |
| `upload_batches` | Batch-level import history (`total_rows`, `valid_rows`, `duplicate_rows`, `invalid_rows`) |
| `transactions` | Core transaction ledger with `source_fingerprint UNIQUE`, `amount > 0`, `is_recurring`, `is_anomaly`, and `is_manual_override` |
| `merchant_rules` | Schema table for merchant matching rules |
| `recurring_payments` | Detected recurring merchant commitments per user (`median_amount`, `frequency`, `last_date`) |
| `anomaly_results` | Flagged outliers with `UNIQUE(transaction_id, user_id)`, `detection_method`, `review_priority`, and `detection_note` |
| `category_corrections` | Audit trail recording `old_category_id`, `new_category_id`, `note`, and timestamp for manual overrides |

All connections use `get_connection()` with `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, and `PRAGMA busy_timeout = 5000`. See [docs/database_architecture.md](docs/database_architecture.md) for the full Mermaid ER diagram and constraint map.

---

## Seven-Page Application Explanation

| Page | Purpose & Information Presented | Key Interactions | Backend Modules |
|---|---|---|---|
| **1. Executive Overview** (`pages/1_Executive_Overview.py`) | High-level financial summary: 5 KPI cards (Income, Expenses, Net Savings, Savings Rate, Transactions), Monthly Income vs. Expenses bar chart, Category donut, Top 10 Merchants, Payment Methods, 10 recent transactions, high-priority anomaly alerts, and recurring summary cards. | Switch active profile in sidebar; inspect interactive Plotly tooltips. | `src/analytics/financial.py`, `src/utils/ui_helpers.py` |
| **2. Personal Analytics** (`pages/2_Personal_Analytics.py`) | Deep-dive per-user trends: KPI row, date-range and excluded-transfer banner, monthly income/expenses, monthly net savings bar chart, category donut + percentage table, Top 12 Merchants, payment channel bars, MoM expense change %, and income breakdown. | Switch active profile in sidebar; expand/inspect charts and category table. | `src/analytics/financial.py`, `src/utils/ui_helpers.py` |
| **3. Transaction Explorer** (`pages/3_Transaction_Explorer.py`) | Full searchable transaction ledger with filtered debit/credit/net metrics and status badges (`🔁` recurring, `⚠️` anomaly, `✏️` manual override). | Filter by description, date range, category, merchant, type, and payment method; toggle column visibility; export filtered rows as CSV; submit manual category corrections. | `src/categorization/manual_correction.py`, `src/utils/database.py` |
| **4. Recurring Payments** (`pages/4_Recurring_Payments.py`) | Detected monthly and weekly commitments with typical amount, frequency, occurrence count, last payment, estimated next payment `(est.)`, confidence status (`Confirmed`/`Likely`), horizontal bar chart, and detection notes. | Re-run detection (`Re-detect Recurring`); expand merchant detection notes. | `src/detection/recurring.py`, `src/utils/ui_helpers.py` |
| **5. Anomaly Insights** (`pages/5_Anomaly_Insights.py`) | Statistical review queue showing High/Medium/Low priority counts, flagged table, amount histogram, category anomaly bars, and per-transaction evidence (`IQR` fence or `Z-score`). | Filter by priority, method, and category; inspect transaction detail; acknowledge reviewed anomalies; re-run detection. | `src/detection/anomaly.py`, `src/utils/ui_helpers.py` |
| **6. Multi-User Insights** (`pages/6_MultiUser_Insights.py`) | Cross-profile comparison using pseudonymous labels (`User A`, `User B`, `User C`): summary table, income vs. expenses bars, aggregate monthly trends, category comparison across users, aggregate category totals, and recurring/anomaly rates without exposing raw descriptions. | Compare aggregate patterns across all profiles in the database. | `src/analytics/multiuser.py`, `src/analytics/financial.py` |
| **7. Data Management** (`pages/7_Data_Management.py`) | Four-tab ingestion & lifecycle console: **Upload File**, **Load Sample Data**, **Import History**, and **Delete Upload Data**. | Upload CSV/XLSX (50 MB limit), inspect column mapping/preview/validation, trigger one-click import + categorization + detection, view `upload_batches`, or atomically delete a user's data via `DELETE <user_id>` confirmation. | `src/ingestion/pipeline.py`, `loader.py`, `column_mapper.py`, `validator.py`, `categorizer.py`, `recurring.py`, `anomaly.py` |

---

## Installation Instructions

### macOS / Linux

1. Verify Python 3.9 or higher is installed:
   ```bash
   python3 --version
   ```
2. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/chethanhs-tech/FINVISTA.git
   cd FINVISTA
   ```
3. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Install dependencies:
   ```bash
   python3 -m pip install -r requirements.txt
   ```
5. Launch the application:
   ```bash
   python3 -m streamlit run app.py
   ```

### Windows (PowerShell)

1. Verify Python 3.9 or higher is installed:
   ```powershell
   python --version
   ```
2. Clone the repository and enter the project folder:
   ```powershell
   git clone https://github.com/chethanhs-tech/FINVISTA.git
   cd FINVISTA
   ```
3. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Launch the application:
   ```powershell
   python -m streamlit run app.py
   ```

---

## Running the Application

- **Local URL:** `http://localhost:8501`
- **Default port:** `8501` (override with `--server.port <PORT>`)
- **Database initialization:** On first launch after cloning, `initialize_database()` (via `ensure_working_database()`) automatically copies the included `database/finvista_demo.db` to `database/finvista.db` if `database/finvista.db` does not already exist. Subsequent launches reuse `database/finvista.db` without overwriting your local data, and `database/finvista_demo.db` remains untouched. Additional datasets can also be loaded from **Data Management -> Load Sample Data**.
- **Disposable database mode (optional):** Set `FINVISTA_DB_PATH` to run tests or demonstrations against an isolated SQLite file without modifying `database/finvista.db`:
  ```bash
  FINVISTA_DB_PATH=/tmp/finvista_demo.db python3 -m streamlit run app.py
  ```
- **Stopping the application:** Press `Ctrl+C` in the terminal where Streamlit is running.

### Demo Database Setup & Inspection

FINVISTA uses SQLite for local storage and ships a pre-populated synthetic demo database at `database/finvista_demo.db` (`3,335` transactions across `user_001`, `user_002`, and `user_003`, `43` recurring commitments, and `321` anomaly records).

- **Automatic first-run setup:** Cloning the repository gives you `database/finvista_demo.db`. When you run `python3 -m streamlit run app.py` (macOS/Linux) or `python -m streamlit run app.py` (Windows), FINVISTA creates your local working database at `database/finvista.db` from `database/finvista_demo.db` on first launch and preserves `database/finvista.db` across restarts.
- **Inspect with SQLite CLI:**
  ```bash
  sqlite3 database/finvista_demo.db "PRAGMA integrity_check;"
  sqlite3 database/finvista_demo.db "SELECT user_id, COUNT(*) AS txns FROM transactions GROUP BY user_id;"
  ```
- **Inspect with DB Browser for SQLite:** Open [DB Browser for SQLite](https://sqlitebrowser.org/), choose **Open Database**, and select `database/finvista_demo.db` (or your local `database/finvista.db`).

---

## Running Automated Tests

```bash
python3 -m pytest tests/ -q
```

Verified result: **`333 passed`** (0 failed, 0 skipped, 0 warnings).

| Test Suite | Scope | Tests |
|---|---|---:|
| `tests/test_phase1.py` | File loading, column mapping, validation, cleaning, merchant normalization, SHA-256 deduplication, SQLite schema | 88 |
| `tests/test_phase2.py` | 18-category rule engine, manual overrides, financial math, recurring detection, anomaly detection, multi-user isolation | 88 |
| `tests/test_phase3.py` | Categorization edge cases, P2P heuristics, gateway prefixes, statistical edge cases, isolation hardening | 84 |
| `tests/test_stage1_bugfixes.py` | Stage 1 regressions (`BUG-001`, `BUG-002`, `BUG-003`, `BUG-004`, `BUG-005`, `BUG-009`) | 24 |
| `tests/test_stabilization.py` | Stabilization & final QA regressions (`BUG-007`, `BUG-008`, `BUG-011`, `BUG-012`, `BUG-013`, `BUG-014..017`) | 49 |
| **Total** | | **333** |

---

## Dataset Provenance

The sample datasets in `data/sample/` originate from synthetic/anonymized Indian banking data (`abhiminav/personal-finance-intelligence` on GitHub) in INR spanning October 2025 – September 2026:

| File | Profile | Format | Transactions | Notes |
|---|---|---|---:|---|
| `data/sample/bank_a_user_001.csv` | `user_001` | Bank A (`Debit`/`Credit`) | 471 | Baseline 12-month profile |
| `data/sample/bank_b_user_001.csv` | `user_002` | Bank B (`Withdrawal`/`Deposit`) | 471 | Identical underlying transactions reformatted for Bank B parser testing |
| `data/sample/synthetic_12_month_statement.csv` | `user_003` | Bank A (`Debit`/`Credit`) | 2,393 | High-volume 12-month profile used as primary demo view |
| `data/sample/bank_c_user_001.csv` | Upload test | Bank C (8 header rows + `Dr/Cr`) | 10 valid / 2 invalid | Exercises multi-row header skipping and footer validation rejection |

No real personal financial data is stored in this repository. The external Mendeley secondary dataset was not integrated due to access issues during development.

---

## Data Storage and Privacy

- **Local-only execution:** FINVISTA makes zero external network or API calls; all parsing, categorization, and SQLite queries execute locally.
- **Excluded artifacts (`.gitignore`):** `database/*.db` (including your local `database/finvista.db`), `-wal`, `-shm`, `*.sqlite*`, `data/raw/`, `data/processed/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.env*`, `.streamlit/secrets.toml`, and `.DS_Store` are excluded from version control; only the sanitized synthetic `database/finvista_demo.db` is tracked for first-run setup.
- **Profile isolation vs. authentication:** All SQL queries bind `WHERE user_id = ?` and aggregate views omit raw descriptions, but the sidebar selector switches profiles without login credentials and is intended strictly for local single-user or demonstration environments.

---

## Limitations

1. **No authentication or authorization:** Profile switching is simulated in session state; do not expose the dashboard on a shared network or import sensitive real bank statements without adding HTTP authentication and TLS.
2. **INR currency only:** Multi-currency statements and FX conversion are not supported.
3. **CSV and XLSX/XLS only:** PDF bank statements and live bank/account-aggregator APIs are not supported.
4. **Rule-based and statistical methods only:** Categorization relies on deterministic regex rules (not ML models); anomaly detection requires `>= 3` transactions per category for statistical validity.
5. **Estimated recurring dates:** `Next Expected (est.)` dates are median-interval projections from historical transactions, not bank-confirmed schedules.
6. **Single-node SQLite concurrency:** Configured with WAL mode and `busy_timeout = 5000` for local/demo workflows, not high-concurrency multi-user production servers.
7. **Demo dataset category coverage:** 11 of 18 categories contain rows in the synthetic sample dataset; the remaining 7 (`Healthcare`, `Education`, `Entertainment`, `Travel`, `Refunds`, `Cash Withdrawals`, `Other`) are verified via unit tests.

---

## Future Enhancements

- User authentication and session access control (OAuth / SSO)
- Multi-currency support with conversion rates
- PDF bank statement extraction
- Category budgets with threshold alerts
- Customer segmentation and time-series forecasting
- PostgreSQL backend migration and `ON DELETE CASCADE` schema constraints
- Automated PDF/Excel summary exports under `src/reporting/`

---

## Documentation Links

- [System Architecture](docs/architecture.md)
- [Database Architecture & ER Diagram](docs/database_architecture.md)
- [Final Verification Report](docs/final_verification_report.md)
- [Production Readiness Report](docs/production_readiness_report.md)
- [College Demo Execution Report](docs/college_demo_execution_report.md)
- [College Presentation Guide](docs/college_presentation_guide.md)
- [Academic Demo Guide](docs/demo_guide.md)
- [Complete Project & Run Guide](docs/project_complete_guide.md)
- [Demo Walkthrough](reports/demo_walkthrough.md)
- [Remaining Issues & Limitations](docs/remaining_issues.md)
- [Technical Decisions Log](docs/decisions.md)
- [Project Plan](plan.md)

---

## Release History

| Version | Tag / Commit | Summary |
|---|---|---|
| **v1.0** | `51d90c8` | Initial 6-phase release: ingestion, cleaning, 18-category engine, recurring/anomaly detection, 7-page dashboard, docs |
| **v1.1.0** | `d541407` (`v1.1.0`) | Stage 1 bugfixes (`BUG-001`..`BUG-005`, `BUG-009`), 50 MB upload enforcement, recurring proxy scope, atomic deletion |
| **v1.1.1** | `7e8a24a` (`v1.1.1`) / `be2ad18` | Stabilization (`BUG-007`, `BUG-011`..`BUG-013`), `FINVISTA_DB_PATH` support (`BUG-014`), Plotly & dark-theme fixes (`BUG-015`..`BUG-017`), 333 passing tests, full browser verification |

---

## Author & Repository Information

- **Author:** Chethan H S
- **Repository:** [https://github.com/chethanhs-tech/FINVISTA](https://github.com/chethanhs-tech/FINVISTA)
- **Local Scope:** Academic / Portfolio Financial Analytics Platform
