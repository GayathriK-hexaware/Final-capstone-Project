from decimal import Decimal
import pytest
from dao.governance_service_impl import GovernanceServiceImpl
from entity.ai_model import AIModel
from entity.budget import Budget
from entity.department import Department
from entity.prompt_template import PromptTemplate
from entity.user import User
from exception.governance_exceptions import (
    BudgetExceededException,
    GovernanceException,
    RecordNotFoundException,
    ResolutionNoteRequiredException,
    UnapprovedModelException,
    UnapprovedPromptException,
)
from util.db_conn_util import DBConnUtil
from dao.activity_log_dao import ActivityLogDAO


@pytest.fixture
def service():
    svc = GovernanceServiceImpl("config.ini")
    conn = DBConnUtil.get_sql_connection("config.ini")
    created_depts: list[int] = []
    created_models: list[int] = []
    created_prompts: list[int] = []

    yield svc, created_depts, created_models, created_prompts

    # Cleanup rows created during each test so sample data stays intact
    cur = conn.cursor()
    try:
        for dept_id in created_depts:
            cur.execute("DELETE FROM violations WHERE department_id = ?;", (dept_id,))
            cur.execute("DELETE FROM usage_events WHERE department_id = ?;", (dept_id,))
            cur.execute("DELETE FROM department_budgets WHERE department_id = ?;", (dept_id,))
            cur.execute(
                "DELETE FROM prompt_tags WHERE prompt_id IN (SELECT prompt_id FROM prompt_templates WHERE author_id IN (SELECT user_id FROM users WHERE department_id = ?));",
                (dept_id,),
            )
            cur.execute(
                "DELETE FROM prompt_templates WHERE author_id IN (SELECT user_id FROM users WHERE department_id = ?);",
                (dept_id,),
            )
            cur.execute("DELETE FROM users WHERE department_id = ?;", (dept_id,))
            cur.execute("DELETE FROM departments WHERE department_id = ?;", (dept_id,))

        for pid in created_prompts:
            cur.execute("DELETE FROM usage_events WHERE prompt_id = ?;", (pid,))
            cur.execute("DELETE FROM prompt_tags WHERE prompt_id = ?;", (pid,))
            cur.execute("DELETE FROM prompt_templates WHERE prompt_id = ?;", (pid,))

        for mid in created_models:
            cur.execute("DELETE FROM usage_events WHERE model_id = ?;", (mid,))
            cur.execute("DELETE FROM ai_models WHERE model_id = ?;", (mid,))

        conn.commit()
    finally:
        cur.close()


def _setup_sandbox(svc: GovernanceServiceImpl, depts: list[int], tag: str) -> tuple[int, int]:
    """Creates an isolated test department, user, and 2026-12 budget."""
    dept_id = svc.add_department(Department(name=f"TestDept_{tag}"))
    depts.append(dept_id)
    user_id = svc.add_user(
        User(department_id=dept_id, name="TestUser", email=f"{tag}@test.local", role="Employee")
    )
    svc.set_department_budget(
        Budget(department_id=dept_id, budget_month="2026-12", limit_amount=Decimal("10.00"))
    )
    return dept_id, user_id


# ---------- TC01: BR1 (Approved vs Unapproved Model) ----------
def test_br1_approved_model_allowed(service):
    svc, depts, _, _ = service
    _, user_id = _setup_sandbox(svc, depts, "br1_ok")
    event, warning = svc.log_usage(user_id=user_id, model_id=1, prompt_id=1, tokens_used=1000)
    assert event.event_id is not None
    assert event.cost_amount == Decimal("0.0015")
    assert warning is None


def test_br1_unapproved_model_rejected(service):
    svc, depts, _, _ = service
    _, user_id = _setup_sandbox(svc, depts, "br1_fail")
    with pytest.raises(UnapprovedModelException):
        svc.log_usage(user_id=user_id, model_id=5, prompt_id=1, tokens_used=1000)


# ---------- TC02: BR2 (Approved vs Draft Prompt) ----------
def test_br2_approved_prompt_allowed(service):
    svc, depts, _, prompts = service
    _, user_id = _setup_sandbox(svc, depts, "br2_ok")
    pid = svc.create_prompt_template(
        PromptTemplate(title="ApprovedTestPrompt_BR2", body="Test body", status="Approved", author_id=user_id)
    )
    prompts.append(pid)
    event, _ = svc.log_usage(user_id=user_id, model_id=1, prompt_id=pid, tokens_used=2000)
    assert event.cost_amount == Decimal("0.0030")


def test_br2_draft_prompt_rejected(service):
    svc, depts, _, prompts = service
    _, user_id = _setup_sandbox(svc, depts, "br2_fail")
    pid = svc.create_prompt_template(
        PromptTemplate(title="DraftTestPrompt_BR2", body="Draft body", status="Draft", author_id=user_id)
    )
    prompts.append(pid)
    with pytest.raises(UnapprovedPromptException):
        svc.log_usage(user_id=user_id, model_id=1, prompt_id=pid, tokens_used=1000)


# ---------- TC03: BR3 (Budget Warning at 80% & Block > 100%) ----------
def test_br3_within_budget_with_warning(service):
    svc, depts, models, _ = service
    dept_id, user_id = _setup_sandbox(svc, depts, "br3_warn")
    mid = svc.add_ai_model(
        AIModel(name="TestExpensive_BR3", price_per_1k_tokens=Decimal("8.5000"), is_approved=True)
    )
    models.append(mid)
    # 1000 tokens = 8.50 out of 10.00 (85% -> allowed with warning)
    event, warning = svc.log_usage(user_id=user_id, model_id=mid, prompt_id=1, tokens_used=1000)
    assert event.cost_amount == Decimal("8.5000")
    assert warning is not None and "85.0%" in warning


def test_br3_budget_exceeded_rejected(service):
    svc, depts, models, _ = service
    _, user_id = _setup_sandbox(svc, depts, "br3_block")
    mid = svc.add_ai_model(
        AIModel(name="TestOverLimit_BR3", price_per_1k_tokens=Decimal("12.0000"), is_approved=True)
    )
    models.append(mid)
    with pytest.raises(BudgetExceededException):
        svc.log_usage(user_id=user_id, model_id=mid, prompt_id=1, tokens_used=1000)


# ---------- TC04: BR4 (Violation Resolution Note Required) ----------
def test_br4_resolve_with_note_allowed(service):
    svc, depts, _, _ = service
    dept_id, user_id = _setup_sandbox(svc, depts, "br4_ok")
    with pytest.raises(UnapprovedModelException):
        svc.log_usage(user_id=user_id, model_id=5, prompt_id=1, tokens_used=500)

    open_list = [v for v in svc.get_open_violations() if v.department_id == dept_id]
    assert len(open_list) == 1
    svc.resolve_violation(open_list[0].violation_id, "Reviewed and blocked model access")
    remaining = [v for v in svc.get_open_violations() if v.department_id == dept_id]
    assert len(remaining) == 0


def test_br4_resolve_empty_note_rejected(service):
    svc, _, _, _ = service
    with pytest.raises(ResolutionNoteRequiredException):
        svc.resolve_violation(violation_id=1, resolution_note="   ")


# ---------- TC05: Core Logic (Lifecycle & Cost Calculation) ----------
def test_prompt_lifecycle_transitions(service):
    svc, depts, _, prompts = service
    _, user_id = _setup_sandbox(svc, depts, "lifecycle")
    pid = svc.create_prompt_template(
        PromptTemplate(title="LifecyclePrompt_TC05", body="Body", status="Draft", author_id=user_id)
    )
    prompts.append(pid)

    for next_state in ("InReview", "Approved", "Retired"):
        svc.update_prompt_status(pid, next_state)
        matched = [p for p in svc.get_all_prompts() if p.prompt_id == pid][0]
        assert matched.status == next_state


def test_cost_calculation_two_sets(service):
    svc, depts, _, _ = service
    _, user_id = _setup_sandbox(svc, depts, "calc")
    # Set 1: gpt-4o-mini (0.0015/1k) * 4000 tokens = 0.0060
    ev1, _ = svc.log_usage(user_id=user_id, model_id=1, prompt_id=1, tokens_used=4000)
    # Set 2: gpt-4o (0.0050/1k) * 3000 tokens = 0.0150
    ev2, _ = svc.log_usage(user_id=user_id, model_id=2, prompt_id=2, tokens_used=3000)
    assert ev1.cost_amount == Decimal("0.0060")
    assert ev2.cost_amount == Decimal("0.0150")


# ---------- TC06: Reports R1–R3 ----------
def test_report_r1_monthly_cost(service):
    svc, _, _, _ = service
    rows = svc.report_monthly_cost_by_department()
    assert len(rows) >= 1
    assert "department_name" in rows[0] and "total_cost" in rows[0]


def test_report_r2_most_used_prompts(service):
    svc, _, _, _ = service
    rows = svc.report_most_used_prompts()
    assert len(rows) >= 5
    assert rows[0]["usage_count"] >= rows[-1]["usage_count"]


def test_report_r3_violations_by_type(service):
    svc, _, _, _ = service
    rows = svc.report_violations_by_type()
    assert len(rows) >= 1
    assert "violation_type" in rows[0] and "total_violations" in rows[0]


# ---------- TC07: RecordNotFoundException ----------
def test_not_found_user_raises_exception(service):
    svc, _, _, _ = service
    with pytest.raises(RecordNotFoundException):
        svc.log_usage(user_id=999999, model_id=1, prompt_id=1, tokens_used=1000)


def test_not_found_violation_raises_exception(service):
    svc, _, _, _ = service
    with pytest.raises(RecordNotFoundException):
        svc.resolve_violation(violation_id=999999, resolution_note="Valid note")


# ---------- TC08: Input / Domain Validation ----------
def test_invalid_tokens_and_status_rejected(service):
    svc, _, _, _ = service
    with pytest.raises(GovernanceException):
        svc.log_usage(user_id=1, model_id=1, prompt_id=1, tokens_used=0)
    with pytest.raises(GovernanceException):
        svc.update_prompt_status(prompt_id=1, new_status="UnknownStatus")


from dao.activity_log_dao import ActivityLogDAO


# ---------- Extra 1: MongoDB Activity Log (Insert, Find & Aggregation) ----------
def test_mongodb_activity_log_and_aggregation():
    mongo_dao = ActivityLogDAO("config.ini")
    inserted_id = mongo_dao.log_activity(
        operation_name="UNIT_TEST_EVENT",
        record_id=88888,
        performed_by="PytestRunner",
        details={"source": "unit_test"},
    )
    assert inserted_id is not None

    found = mongo_dao.find_by_record_id(88888)
    assert any(doc["operation_name"] == "UNIT_TEST_EVENT" for doc in found)

    counts = mongo_dao.count_by_operation_type()
    assert any(row["_id"] == "UNIT_TEST_EVENT" and row["count"] >= 1 for row in counts)

    mongo_dao._collection.delete_many({"record_id": 88888})


# ---------- Extra 2: Transaction Rollback on Invalid Tag ID ----------
def test_create_prompt_invalid_tag_rolls_back(service):
    svc, depts, _, _ = service
    _, user_id = _setup_sandbox(svc, depts, "rollback")
    title = "RollbackPrompt_TC_Extra"

    with pytest.raises(RecordNotFoundException):
        svc.create_prompt_template(
            PromptTemplate(
                title=title,
                body="Should roll back",
                status="Draft",
                author_id=user_id,
                tag_ids=[999999],
            )
        )

    assert all(p.title != title for p in svc.get_all_prompts())
