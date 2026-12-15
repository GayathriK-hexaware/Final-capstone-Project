from datetime import datetime
from decimal import Decimal, InvalidOperation
from dao.activity_log_dao import ActivityLogDAO
from dao.governance_service_impl import GovernanceServiceImpl
from entity.ai_model import AIModel
from entity.budget import Budget
from entity.department import Department
from entity.prompt_template import PromptTemplate
from entity.tag import Tag
from entity.user import User
from exception.governance_exceptions import GovernanceException




class MainModule:
    def __init__(self, config_path: str = "config.ini") -> None:
        self._service = GovernanceServiceImpl(config_path)
        self._activity_dao = ActivityLogDAO(config_path)

    # ---------- Safe Input Helpers (Menu Never Crashes) ----------
    @staticmethod
    def _print_table(headers: list[str], rows: list[list[object]]) -> None:
        if not rows:
            print("  (No records found)")
            return
        str_rows = [[str(cell) for cell in row] for row in rows]
        widths = [
            max(len(headers[i]), max(len(r[i]) for r in str_rows))
            for i in range(len(headers))
        ]
        sep = "  +" + "+".join("-" * (w + 2) for w in widths) + "+"
        header_line = "  | " + " | ".join(
            headers[i].ljust(widths[i]) for i in range(len(headers))
        ) + " |"
        print(sep)
        print(header_line)
        print(sep)
        for r in str_rows:
            print(
                "  | "
                + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers)))
                + " |"
            )
        print(sep)

    @staticmethod
    def _read_non_empty(prompt: str) -> str:
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("  [!] Input cannot be empty. Please try again.")

    @staticmethod
    def _read_int(prompt: str, min_val: int = 1) -> int:
        while True:
            raw = input(prompt).strip()
            try:
                num = int(raw)
                if num < min_val:
                    print(f"  [!] Enter a number >= {min_val}.")
                    continue
                return num
            except ValueError:
                print("  [!] Invalid integer. Please enter digits only.")

    @staticmethod
    def _read_decimal(prompt: str, min_val: Decimal = Decimal("0")) -> Decimal:
        while True:
            raw = input(prompt).strip()
            try:
                val = Decimal(raw)
                if val < min_val:
                    print(f"  [!] Value must be >= {min_val}.")
                    continue
                return val
            except InvalidOperation:
                print("  [!] Invalid decimal number (example: 50.00).")

    @staticmethod
    def _read_bool(prompt: str) -> bool:
        while True:
            raw = input(prompt).strip().lower()
            if raw in ("y", "yes", "1", "true"):
                return True
            if raw in ("n", "no", "0", "false"):
                return False
            print("  [!] Enter yes/y or no/n.")

    @staticmethod
    def _read_month(prompt: str) -> str:
        while True:
            raw = input(prompt).strip()
            try:
                datetime.strptime(raw, "%Y-%m")
                return raw
            except ValueError:
                print("  [!] Invalid format. Use YYYY-MM (example: 2026-12).")

    # ---------- Menu Actions ----------
    def _register_master_data(self) -> None:
        print("\n--- FR1: Register Department / User / AI Model ---")
        print("1. Add Department | 2. Add User | 3. Add AI Model | 4. View All Models")
        sub = input("Choose option: ").strip()

        if sub == "1":
            name = self._read_non_empty("Department name: ")
            dept_id = self._service.add_department(Department(name=name))
            print(f"  [OK] Department created with ID: {dept_id}")

        elif sub == "2":
            dept_id = self._read_int("Department ID: ")
            name = self._read_non_empty("User name: ")
            email = self._read_non_empty("Email: ")
            role = self._read_non_empty("Role (Employee/PromptAuthor/Reviewer/Admin): ")
            if role not in ("Employee", "PromptAuthor", "Reviewer", "Admin"):
                print("  [!] Role must be Employee, PromptAuthor, Reviewer, or Admin.")
                return
            user_id = self._service.add_user(
                User(department_id=dept_id, name=name, email=email, role=role)
            )
            print(f"  [OK] User created with ID: {user_id}")

        elif sub == "3":
            name = self._read_non_empty("AI Model name: ")
            price = self._read_decimal("Price per 1,000 tokens (e.g., 0.0020): ")
            approved = self._read_bool("Is model approved? (y/n): ")
            model_id = self._service.add_ai_model(
                AIModel(name=name, price_per_1k_tokens=price, is_approved=approved)
            )
            print(f"  [OK] AI Model created with ID: {model_id}")

        elif sub == "4":
            rows = [[m.model_id, m.name, f"{m.price_per_1k_tokens}", "Yes" if m.is_approved else "No"] for m in self._service.get_all_models()]
            self._print_table(["ID", "Model Name", "Rate / 1k", "Approved"], rows)
        else:
            print("  [!] Invalid option.")


    def _manage_prompts(self) -> None:
        print("\n--- FR2: Prompt Library & Approval ---")
        print("1. Add Tag | 2. Create Prompt | 3. Change Prompt Status | 4. View All Prompts")
        sub = input("Choose option: ").strip()

        if sub == "1":
            name = self._read_non_empty("Tag name: ")
            tag_id = self._service.add_tag(Tag(name=name))
            print(f"  [OK] Tag created with ID: {tag_id}")

        elif sub == "2":
            title = self._read_non_empty("Prompt title: ")
            body = self._read_non_empty("Prompt body: ")
            author_id = self._read_int("Author User ID: ")
            raw_tags = input("Comma-separated Tag IDs (optional, e.g., 1,2): ").strip()
            tag_ids: list[int] = []
            if raw_tags:
                try:
                    tag_ids = [int(x.strip()) for x in raw_tags.split(",") if x.strip()]
                except ValueError:
                    print("  [!] Tag IDs must be comma-separated numbers.")
                    return
            prompt_id = self._service.create_prompt_template(
                PromptTemplate(
                    title=title, body=body, status="Draft", author_id=author_id, tag_ids=tag_ids
                )
            )
            print(f"  [OK] Prompt created in 'Draft' status with ID: {prompt_id}")

        elif sub == "3":
            prompt_id = self._read_int("Prompt ID: ")
            status = self._read_non_empty("New status (Draft/InReview/Approved/Retired): ")
            self._service.update_prompt_status(prompt_id, status)
            print(f"  [OK] Prompt {prompt_id} updated to '{status}'.")

        elif sub == "4":
            rows = [[p.prompt_id, p.title, p.status, p.author_id, p.tag_ids] for p in self._service.get_all_prompts()]
            self._print_table(["ID", "Title", "Status", "Author", "Tags"], rows)
        else:
            print("  [!] Invalid option.")


    def _log_usage_event(self) -> None:
        print("\n--- FR3: Log AI Model Usage ---")
        user_id = self._read_int("User ID: ")
        model_id = self._read_int("AI Model ID: ")
        prompt_id = self._read_int("Prompt Template ID: ")
        tokens = self._read_int("Tokens used: ", min_val=1)

        event, warning = self._service.log_usage(user_id, model_id, prompt_id, tokens)
        print(f"  [OK] Usage logged (Event ID={event.event_id}, Cost={event.cost_amount})")
        if warning:
            print(f"  {warning}")

    def _manage_budgets(self) -> None:
        print("\n--- FR4: Department Monthly Budgets ---")
        print("1. Set / Update Monthly Budget | 2. View Budget Status")
        sub = input("Choose option: ").strip()

        if sub == "1":
            dept_id = self._read_int("Department ID: ")
            month = self._read_month("Budget Month (YYYY-MM): ")
            limit_amt = self._read_decimal("Monthly Limit Amount: ", min_val=Decimal("0.01"))
            budget_id = self._service.set_department_budget(
                Budget(department_id=dept_id, budget_month=month, limit_amount=limit_amt)
            )
            print(f"  [OK] Budget saved with ID: {budget_id}")

        elif sub == "2":
            dept_id = self._read_int("Department ID: ")
            month = self._read_month("Budget Month (YYYY-MM): ")
            info = self._service.get_budget_status(dept_id, month)
            print(
                f"  Dept={info['department_id']} | Month={info['budget_month']} | "
                f"Spent={info['spent_amount']} / {info['limit_amount']} ({info['used_percent']}%)"
            )
        else:
            print("  [!] Invalid sub-option.")

    def _manage_violations(self) -> None:
        print("\n--- FR5: Policy Violations ---")
        print("1. View Open Violations | 2. Resolve Violation")
        sub = input("Choose option: ").strip()

        if sub == "1":
            rows = [[v.violation_id, v.department_id, v.violation_type, v.status] for v in self._service.get_open_violations()]
            self._print_table(["ID", "Dept ID", "Violation Type", "Status"], rows)


        elif sub == "2":
            violation_id = self._read_int("Violation ID: ")
            note = input("Resolution note: ")  # Pass directly so BR4 can validate empty note
            self._service.resolve_violation(violation_id, note)
            print(f"  [OK] Violation {violation_id} marked Resolved.")
        else:
            print("  [!] Invalid sub-option.")

    def _show_reports(self) -> None:
        print("\n--- Governance Reports (R1–R3) ---")
        print("1. R1: Cost per Department per Month")
        print("2. R2: Most Used Prompt Templates")
        print("3. R3: Violations by Type")
        sub = input("Choose report: ").strip()

        if sub == "1":
            rows = [[r["department_name"], r["usage_month"], r["total_cost"]] for r in self._service.report_monthly_cost_by_department()]
            self._print_table(["Department", "Month", "Total Cost"], rows)
        elif sub == "2":
            rows = [[r["prompt_id"], r["title"], r["usage_count"], r["total_tokens"]] for r in self._service.report_most_used_prompts()]
            self._print_table(["ID", "Prompt Title", "Uses", "Total Tokens"], rows)
        elif sub == "3":
            rows = [[r["violation_type"], r["total_violations"], r["open_count"]] for r in self._service.report_violations_by_type()]
            self._print_table(["Violation Type", "Total", "Open"], rows)
        else:
            print("  [!] Invalid option.")


    def _show_mongo_activity_log(self) -> None:
        print("\n--- MongoDB Activity Log & Aggregation ---")
        print("1. Recent Logs | 2. Find by Record ID | 3. Operation Counts (Aggregation)")
        sub = input("Choose option: ").strip()

        if sub == "1":
            rows = [[str(d.get("timestamp"))[:19], d.get("operation_name"), d.get("record_id"), d.get("performed_by"), d.get("details")] for d in self._activity_dao.get_recent_logs(10)]
            self._print_table(["Timestamp (UTC)", "Operation", "Record ID", "By", "Details"], rows)
        elif sub == "2":
            rec_id = self._read_int("Record ID: ")
            rows = [[str(d.get("timestamp"))[:19], d.get("operation_name"), d.get("performed_by"), d.get("details")] for d in self._activity_dao.find_by_record_id(rec_id)]
            self._print_table(["Timestamp (UTC)", "Operation", "By", "Details"], rows)
        elif sub == "3":
            rows = [[r["_id"], r["count"]] for r in self._activity_dao.count_by_operation_type()]
            self._print_table(["Operation Type", "Count"], rows)

        else:
            print("  [!] Invalid option.")

    def main(self) -> None:
        print("=====================================================")
        print("   GenAI Usage Governance & Prompt Library Hub")
        print("=====================================================")
        while True:
            print("\nMain Menu:")
            print("1. FR1 - Register Department / User / AI Model")
            print("2. FR2 - Manage Prompt Templates & Tags")
            print("3. FR3 - Log AI Usage Event")
            print("4. FR4 - Manage Department Budgets")
            print("5. FR5 - View & Resolve Policy Violations")
            print("6. Reports (R1, R2, R3)")
            print("7. MongoDB Activity Log & Counts")
            print("0. Exit")

            choice = input("Enter choice: ").strip()
            try:
                if choice == "1":
                    self._register_master_data()
                elif choice == "2":
                    self._manage_prompts()
                elif choice == "3":
                    self._log_usage_event()
                elif choice == "4":
                    self._manage_budgets()
                elif choice == "5":
                    self._manage_violations()
                elif choice == "6":
                    self._show_reports()
                elif choice == "7":
                    self._show_mongo_activity_log()
                elif choice == "0":
                    print("Exiting GenAI Governance Hub. Goodbye!")
                    break
                else:
                    print("  [!] Invalid choice. Select 0–7.")
            except GovernanceException as ge:
                print(f"  [POLICY / DATA ERROR] {ge}")
            except Exception as ex:
                print(f"  [UNEXPECTED ERROR] {ex}")


if __name__ == "__main__":
    MainModule().main()

                    
