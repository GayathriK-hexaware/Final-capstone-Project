# GenAI Usage Governance and Prompt Library Hub

A layered, console-based Python capstone application backed by **Microsoft SQL Server** (`pyodbc`) and **MongoDB** (`pymongo`) to govern enterprise AI model usage, manage prompt template approvals, enforce monthly department budgets, and track policy violations.

---

## 1. Architecture & Project Structure

```text
Genai_governance_hub/
├── config.ini                         # SQL Server & MongoDB connection settings
├── README.md
├── docs/
│   └── ER_diagram.png                 # 3NF Entity-Relationship Diagram
├── sql/
│   ├── 01_tables.sql                  # Schema DDL (9 tables in 3NF)
│   ├── 02_sample_data.sql             # Master (5+ rows) & Transaction (15+ rows) seed data
│   └── 03_reports.sql                 # SQL View & Reports R1–R3
├── entity/                            # Pure domain entities (private attrs + @property)
├── dao/                               # ABC service contract, SQL Server DAO & MongoDB DAO
├── exception/                         # Custom exception hierarchy
├── util/                              # Config reader & DB connection factories
├── main/
│   └── main_module.py                 # Menu-driven console application
└── tests/
    └── test_governance.py             # 18 automated pytest unit tests
```

---

## 2. Prerequisites & Setup

* **Python:** 3.13+
* **Database:** Microsoft SQL Server (Express/Developer) with **ODBC Driver 18 for SQL Server**
* **NoSQL Audit Store:** MongoDB Community Server (`mongodb://localhost:27017`)

### Install Dependencies
```bash
pip install pyodbc pymongo pytest
```

### Configure Connection (`config.ini`)
Update `config.ini` in the project root with your SQL Server instance and MongoDB URI (no credentials are hard-coded in source files):
```ini
[database]
driver = ODBC Driver 18 for SQL Server
server = YOUR_SERVER\SQLEXPRESS
database = genai_governance_db
trusted_connection = yes
trust_server_certificate = yes

[mongodb]
uri = mongodb://localhost:27017
database = genai_governance_logs
```

### Database Initialization (Run in Order)
Execute the SQL scripts in SSMS or Azure Data Studio:
1. `sql/01_tables.sql` — Creates `genai_governance_db` and 9 normalised tables.
2. `sql/02_sample_data.sql` — Inserts seed data (5+ rows per master table, 15 usage events).
3. `sql/03_reports.sql` — Creates `vw_department_monthly_cost` and verifies reports R1–R3.

---

## 3. How to Run the Application & Tests

### Run Console Application
```bash
python -m main.main_module
```

### Run Unit Tests (`pytest`)
```bash
pytest -v
```

---

## 4. Business Rules Enforced (BR1–BR4)

| Rule | Description | Exception Raised |
|---|---|---|
| **BR1** | Only models with `is_approved = 1` can be invoked. | `UnapprovedModelException` |
| **BR2** | Only prompts in `Approved` status can be used. | `UnapprovedPromptException` |
| **BR3** | Usage is blocked once the monthly budget is exceeded (warning shown at >= 80%). | `BudgetExceededException` |
| **BR4** | A policy violation cannot be closed without a non-empty resolution note. | `ResolutionNoteRequiredException` |

---

## 5. Assumptions

1. Budget tracking operates on the current calendar month (`YYYY-MM`) derived from system time when `log_usage` is invoked.
2. Cost calculation uses exact `decimal.Decimal` arithmetic (`(tokens_used / 1000) * price_per_1k_tokens`, rounded to 4 decimal places) to avoid floating-point precision loss.
3. Policy violations blocked before execution are recorded in `violations` with `event_id = NULL` so audit trails remain intact without polluting `usage_events`.
4. Unit tests create isolated sandbox records and clean them up after execution so sample seed data remains unchanged.

---

## 6. AI Assistant Disclosure

An AI assistant was used for syntax verification, formatting console table output, and refining unit test edge cases. All architecture, SQL schemas, business rules, and application logic were implemented and verified by me.

