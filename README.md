# Final Capstone Project — GenAI Usage Governance & Prompt Library Hub

An enterprise console-based governance application built on the **Python Track** (**Microsoft SQL Server** + **MongoDB**) to regulate generative AI model usage, manage prompt template approval workflows, enforce monthly department budgets, and track policy violations.

* **Project Source Folder:** [`Genai_governance_hub/`](./Genai_governance_hub)
* **Technical Setup & Run Guide:** [`Genai_governance_hub/README.md`](./Genai_governance_hub/README.md)

---

## Project Overview

* **Domain:** Enterprise AI Governance & Platform Engineering
* **Problem Statement:** Teams adopt generative AI models without central oversight, leading to uncontrolled token spend, usage of unapproved models, and unreviewed prompts.
* **Key Capabilities:**
  * Master management for departments, users, approved/unapproved AI models, and tags.
  * Prompt template lifecycle management (`Draft` -> `InReview` -> `Approved` -> `Retired`) with many-to-many tagging.
  * Real-time token cost calculation (`decimal.Decimal`), atomic SQL Server transactions, and budget enforcement (80% warning threshold, 100% hard block).
  * Policy violation logging and reviewer resolution workflow.
  * Governance analytics reports (`R1`–`R3`) and MongoDB `activity_log` audit trail with aggregation counts.

---

## Sprint Delivery Plan & Milestones

This capstone was delivered across three structured sprints following a layered architecture (`entity`, `dao`, `exception`, `util`, `main`, `tests`):

### Sprint 1 — Database Design & Domain Model (`tag: sprint-1`)
* **Goal:** Design a normalised 3NF relational schema and pure domain entities.
* **Deliverables:**
  * 3NF ER Diagram (`docs/er_diagram.png`) covering 8 core entities and the `prompt_tags` junction table.
  * T-SQL scripts for table creation (`01_tables.sql`), sample seed data with 5+ master rows and 15 transaction rows (`02_sample_data.sql`), and SQL view + analytical reports (`03_reports.sql`).
  * Encapsulated Python entity classes (`entity/`) using private attributes and `@property` accessors without business logic.

### Sprint 2 — Data Access, Business Rules & Audit Logging (`tag: sprint-2`)
* **Goal:** Implement database connectivity, service contracts, business rules (`BR1`–`BR4`), and MongoDB logging.
* **Deliverables:**
  * Externalized configuration (`config.ini`) with `PropertyUtil` and `DBConnUtil` for SQL Server (`pyodbc`) and MongoDB (`pymongo`).
  * Abstract service contract (`GovernanceService`) and parameterised SQL implementation (`GovernanceServiceImpl`) with `commit`/`rollback` transaction control.
  * Custom exception hierarchy (`exception/`) enforcing approved models, approved prompts, budget limits, and mandatory resolution notes.
  * MongoDB `activity_log` DAO (`ActivityLogDAO`) supporting event insertion, record/date lookups, and operation-type aggregation.

### Sprint 3 — Console Application, Unit Testing & Delivery (`tag: sprint-3`)
* **Goal:** Build a crash-proof menu-driven console UI, automated test suite, and final documentation.
* **Deliverables:**
  * Loop-driven console application (`main/main_module.py`) covering `FR1`–`FR5`, `R1`–`R3`, and MongoDB audit views with input validation.
  * Automated `pytest` suite (`tests/test_governance.py`) with **18 passing unit tests** covering business rules, cost calculations, reports, transactions, and exceptions.
  * Complete setup instructions and documentation.
