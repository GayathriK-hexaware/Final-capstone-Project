from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from dao.activity_log_dao import ActivityLogDAO
from dao.governance_service import GovernanceService
from entity.ai_model import AIModel
from entity.budget import Budget
from entity.department import Department
from entity.prompt_template import PromptTemplate
from entity.tag import Tag
from entity.usage_event import UsageEvent
from entity.user import User
from entity.violation import Violation
from exception.governance_exceptions import (
    BudgetExceededException,
    GovernanceException,
    RecordNotFoundException,
    ResolutionNoteRequiredException,
    UnapprovedModelException,
    UnapprovedPromptException,
)
from util.db_conn_util import DBConnUtil


class GovernanceServiceImpl(GovernanceService):
    VALID_PROMPT_STATUSES = ("Draft", "InReview", "Approved", "Retired")

    def __init__(self, config_path: str = "config.ini") -> None:
        self._conn = DBConnUtil.get_sql_connection(config_path)
        self._activity_dao = ActivityLogDAO(config_path)

    # ---------- FR1: Master registrations ----------
    def add_department(self, department: Department) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO departments (name) OUTPUT INSERTED.department_id VALUES (?);",
                (department.name.strip(),),
            )
            dept_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._activity_dao.log_activity(
                "ADD_DEPARTMENT", dept_id, "Admin", {"name": department.name}
            )
            return dept_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def add_user(self, user: User) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM departments WHERE department_id = ?;",
                (user.department_id,),
            )
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Department ID {user.department_id} not found.")

            cursor.execute(
                """
                INSERT INTO users (department_id, name, email, role)
                OUTPUT INSERTED.user_id
                VALUES (?, ?, ?, ?);
                """,
                (user.department_id, user.name.strip(), user.email.strip(), user.role),
            )
            user_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._activity_dao.log_activity(
                "ADD_USER", user_id, "Admin", {"name": user.name, "role": user.role}
            )
            return user_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def add_ai_model(self, model: AIModel) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO ai_models (name, price_per_1k_tokens, is_approved)
                OUTPUT INSERTED.model_id
                VALUES (?, ?, ?);
                """,
                (model.name.strip(), model.price_per_1k_tokens, 1 if model.is_approved else 0),
            )
            model_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._activity_dao.log_activity(
                "ADD_AI_MODEL",
                model_id,
                "Admin",
                {"name": model.name, "is_approved": model.is_approved},
            )
            return model_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def get_all_models(self) -> list[AIModel]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT model_id, name, price_per_1k_tokens, is_approved FROM ai_models ORDER BY model_id;"
            )
            return [
                AIModel(
                    model_id=row[0],
                    name=row[1],
                    price_per_1k_tokens=Decimal(str(row[2])),
                    is_approved=bool(row[3]),
                )
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    # ---------- FR2: Prompt templates & tags ----------
    def add_tag(self, tag: Tag) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO tags (name) OUTPUT INSERTED.tag_id VALUES (?);",
                (tag.name.strip().lower(),),
            )
            tag_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._activity_dao.log_activity("ADD_TAG", tag_id, "PromptAuthor", {"name": tag.name})
            return tag_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def create_prompt_template(self, prompt: PromptTemplate) -> int:
        if prompt.status not in self.VALID_PROMPT_STATUSES:
            raise GovernanceException(f"Invalid prompt status: {prompt.status}")

        cursor = self._conn.cursor()
        try:
            cursor.execute("SELECT 1 FROM users WHERE user_id = ?;", (prompt.author_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Author user ID {prompt.author_id} not found.")

            cursor.execute(
                """
                INSERT INTO prompt_templates (title, body, status, author_id)
                OUTPUT INSERTED.prompt_id
                VALUES (?, ?, ?, ?);
                """,
                (prompt.title.strip(), prompt.body.strip(), prompt.status, prompt.author_id),
            )
            prompt_id = int(cursor.fetchone()[0])

            for tag_id in set(prompt.tag_ids):
                cursor.execute("SELECT 1 FROM tags WHERE tag_id = ?;", (tag_id,))
                if cursor.fetchone() is None:
                    raise RecordNotFoundException(f"Tag ID {tag_id} not found.")
                cursor.execute(
                    "INSERT INTO prompt_tags (prompt_id, tag_id) VALUES (?, ?);",
                    (prompt_id, tag_id),
                )

            self._conn.commit()
            self._activity_dao.log_activity(
                "CREATE_PROMPT",
                prompt_id,
                f"user:{prompt.author_id}",
                {"title": prompt.title, "status": prompt.status},
            )
            return prompt_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def update_prompt_status(self, prompt_id: int, new_status: str) -> None:
        if new_status not in self.VALID_PROMPT_STATUSES:
            raise GovernanceException(f"Invalid prompt status: {new_status}")

        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "UPDATE prompt_templates SET status = ? WHERE prompt_id = ?;",
                (new_status, prompt_id),
            )
            if cursor.rowcount == 0:
                raise RecordNotFoundException(f"Prompt ID {prompt_id} not found.")
            self._conn.commit()
            self._activity_dao.log_activity(
                "UPDATE_PROMPT_STATUS", prompt_id, "Reviewer", {"new_status": new_status}
            )
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def get_all_prompts(self) -> list[PromptTemplate]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT prompt_id, title, body, status, author_id FROM prompt_templates ORDER BY prompt_id;"
            )
            prompts = []
            for row in cursor.fetchall():
                tag_cursor = self._conn.cursor()
                tag_cursor.execute(
                    "SELECT tag_id FROM prompt_tags WHERE prompt_id = ?;", (row[0],)
                )
                t_ids = [r[0] for r in tag_cursor.fetchall()]
                tag_cursor.close()
                prompts.append(
                    PromptTemplate(
                        prompt_id=row[0],
                        title=row[1],
                        body=row[2],
                        status=row[3],
                        author_id=row[4],
                        tag_ids=t_ids,
                    )
                )
            return prompts
        finally:
            cursor.close()

    # ---------- Helper to record policy violation ----------
    def _record_violation(self, department_id: int, violation_type: str) -> None:
        v_cursor = self._conn.cursor()
        try:
            v_cursor.execute(
                """
                INSERT INTO violations (event_id, department_id, violation_type, status)
                VALUES (NULL, ?, ?, 'Open');
                """,
                (department_id, violation_type),
            )
            self._conn.commit()
        finally:
            v_cursor.close()

    # ---------- FR3: Log usage event with BR1, BR2, BR3 & Transaction ----------
    def log_usage(
        self, user_id: int, model_id: int, prompt_id: int, tokens_used: int
    ) -> tuple[UsageEvent, str | None]:
        if tokens_used <= 0:
            raise GovernanceException("Tokens used must be greater than zero.")

        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT department_id, name FROM users WHERE user_id = ?;", (user_id,)
            )
            user_row = cursor.fetchone()
            if user_row is None:
                raise RecordNotFoundException(f"User ID {user_id} not found.")
            dept_id, user_name = int(user_row[0]), user_row[1]

            cursor.execute(
                "SELECT name, price_per_1k_tokens, is_approved FROM ai_models WHERE model_id = ?;",
                (model_id,),
            )
            model_row = cursor.fetchone()
            if model_row is None:
                raise RecordNotFoundException(f"Model ID {model_id} not found.")
            model_name, price_1k, is_approved = (
                model_row[0],
                Decimal(str(model_row[1])),
                bool(model_row[2]),
            )

            cursor.execute(
                "SELECT title, status FROM prompt_templates WHERE prompt_id = ?;",
                (prompt_id,),
            )
            prompt_row = cursor.fetchone()
            if prompt_row is None:
                raise RecordNotFoundException(f"Prompt ID {prompt_id} not found.")
            prompt_title, prompt_status = prompt_row[0], prompt_row[1]

            # BR1: Only approved models may be used
            if not is_approved:
                self._record_violation(dept_id, "UnapprovedModel")
                raise UnapprovedModelException(
                    f"Model '{model_name}' is not approved for enterprise usage."
                )

            # BR2: Only approved prompt templates may be used
            if prompt_status != "Approved":
                self._record_violation(dept_id, "UnapprovedPrompt")
                raise UnapprovedPromptException(
                    f"Prompt '{prompt_title}' is in '{prompt_status}' status (must be Approved)."
                )

            cost = (
                (Decimal(tokens_used) / Decimal("1000")) * price_1k
            ).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

            now = datetime.now()
            current_month = now.strftime("%Y-%m")

            cursor.execute(
                """
                SELECT budget_id, limit_amount, spent_amount
                FROM department_budgets
                WHERE department_id = ? AND budget_month = ?;
                """,
                (dept_id, current_month),
            )
            budget_row = cursor.fetchone()
            if budget_row is None:
                raise RecordNotFoundException(
                    f"No monthly budget configured for department {dept_id} in {current_month}."
                )

            budget_id = int(budget_row[0])
            limit_amt = Decimal(str(budget_row[1]))
            spent_amt = Decimal(str(budget_row[2]))
            new_spent = (spent_amt + cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            # BR3: Block usage if monthly budget is exhausted / exceeded
            if new_spent > limit_amt:
                self._record_violation(dept_id, "BudgetExceeded")
                raise BudgetExceededException(
                    f"Monthly budget exceeded for department {dept_id} "
                    f"(Limit: {limit_amt}, Current: {spent_amt}, Cost: {cost})."
                )

            # Multi-table atomic transaction: insert usage_events + update department_budgets
            cursor.execute(
                """
                INSERT INTO usage_events
                (user_id, department_id, model_id, prompt_id, tokens_used, cost_amount, event_time)
                OUTPUT INSERTED.event_id
                VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (user_id, dept_id, model_id, prompt_id, tokens_used, cost, now),
            )
            event_id = int(cursor.fetchone()[0])

            cursor.execute(
                "UPDATE department_budgets SET spent_amount = ? WHERE budget_id = ?;",
                (new_spent, budget_id),
            )
            self._conn.commit()

            warning_msg = None
            usage_pct = (new_spent / limit_amt) * Decimal("100")
            if usage_pct >= Decimal("80"):
                warning_msg = (
                    f"WARNING: Department {dept_id} has used {usage_pct:.1f}% "
                    f"({new_spent}/{limit_amt}) of its {current_month} budget."
                )

            self._activity_dao.log_activity(
                "LOG_USAGE",
                event_id,
                user_name,
                {
                    "model": model_name,
                    "prompt": prompt_title,
                    "tokens": tokens_used,
                    "cost": str(cost),
                },
            )

            event = UsageEvent(
                event_id=event_id,
                user_id=user_id,
                department_id=dept_id,
                model_id=model_id,
                prompt_id=prompt_id,
                tokens_used=tokens_used,
                cost_amount=cost,
                event_time=now,
            )
            return event, warning_msg
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    # ---------- FR4: Budgets ----------
    def set_department_budget(self, budget: Budget) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM departments WHERE department_id = ?;",
                (budget.department_id,),
            )
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Department ID {budget.department_id} not found.")

            cursor.execute(
                """
                SELECT budget_id FROM department_budgets
                WHERE department_id = ? AND budget_month = ?;
                """,
                (budget.department_id, budget.budget_month),
            )
            existing = cursor.fetchone()
            if existing:
                budget_id = int(existing[0])
                cursor.execute(
                    "UPDATE department_budgets SET limit_amount = ? WHERE budget_id = ?;",
                    (budget.limit_amount, budget_id),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO department_budgets (department_id, budget_month, limit_amount, spent_amount)
                    OUTPUT INSERTED.budget_id
                    VALUES (?, ?, ?, ?);
                    """,
                    (
                        budget.department_id,
                        budget.budget_month,
                        budget.limit_amount,
                        budget.spent_amount,
                    ),
                )
                budget_id = int(cursor.fetchone()[0])

            self._conn.commit()
            self._activity_dao.log_activity(
                "SET_BUDGET",
                budget_id,
                "Admin",
                {"dept_id": budget.department_id, "month": budget.budget_month},
            )
            return budget_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def get_budget_status(self, department_id: int, budget_month: str) -> dict:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                SELECT budget_id, limit_amount, spent_amount
                FROM department_budgets
                WHERE department_id = ? AND budget_month = ?;
                """,
                (department_id, budget_month),
            )
            row = cursor.fetchone()
            if row is None:
                raise RecordNotFoundException(
                    f"Budget not found for department {department_id} ({budget_month})."
                )
            limit_amt = Decimal(str(row[1]))
            spent_amt = Decimal(str(row[2]))
            pct = ((spent_amt / limit_amt) * Decimal("100")).quantize(Decimal("0.01"))
            return {
                "budget_id": row[0],
                "department_id": department_id,
                "budget_month": budget_month,
                "limit_amount": limit_amt,
                "spent_amount": spent_amt,
                "used_percent": pct,
            }
        finally:
            cursor.close()

        # ---------- FR5: Violations ----------
    def get_open_violations(self) -> list[Violation]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                SELECT violation_id, event_id, department_id, violation_type, status, resolution_note, created_at
                FROM violations
                WHERE status = 'Open'
                ORDER BY violation_id;
                """
            )
            return [
                Violation(
                    violation_id=r[0],
                    event_id=r[1],
                    department_id=r[2],
                    violation_type=r[3],
                    status=r[4],
                    resolution_note=r[5],
                    created_at=r[6],
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def resolve_violation(self, violation_id: int, resolution_note: str) -> None:
        # BR4: A violation cannot be closed without a resolution note
        if not resolution_note or not resolution_note.strip():
            raise ResolutionNoteRequiredException(
                "A non-empty resolution note is required to close a violation."
            )

        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                UPDATE violations
                SET status = 'Resolved', resolution_note = ?
                WHERE violation_id = ?;
                """,
                (resolution_note.strip(), violation_id),
            )
            if cursor.rowcount == 0:
                raise RecordNotFoundException(f"Violation ID {violation_id} not found.")
            self._conn.commit()
            self._activity_dao.log_activity(
                "RESOLVE_VIOLATION",
                violation_id,
                "Reviewer",
                {"note": resolution_note.strip()},
            )
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    # ---------- Reports R1–R3 ----------
    def report_monthly_cost_by_department(self) -> list[dict]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                SELECT department_name, usage_month, total_cost
                FROM vw_department_monthly_cost
                ORDER BY usage_month DESC, total_cost DESC;
                """
            )
            return [
                {
                    "department_name": r[0],
                    "usage_month": r[1],
                    "total_cost": Decimal(str(r[2])),
                }
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def report_most_used_prompts(self) -> list[dict]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                SELECT p.prompt_id, p.title, COUNT(u.event_id) AS usage_count,
                       COALESCE(SUM(u.tokens_used), 0) AS total_tokens
                FROM prompt_templates p
                LEFT JOIN usage_events u ON u.prompt_id = p.prompt_id
                GROUP BY p.prompt_id, p.title
                ORDER BY usage_count DESC, total_tokens DESC;
                """
            )
            return [
                {
                    "prompt_id": r[0],
                    "title": r[1],
                    "usage_count": r[2],
                    "total_tokens": r[3],
                }
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def report_violations_by_type(self) -> list[dict]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """
                SELECT violation_type, COUNT(*) AS total_violations,
                       SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) AS open_count
                FROM violations
                GROUP BY violation_type
                ORDER BY total_violations DESC;
                """
            )
            return [
                {
                    "violation_type": r[0],
                    "total_violations": r[1],
                    "open_count": r[2],
                }
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()


 
   


