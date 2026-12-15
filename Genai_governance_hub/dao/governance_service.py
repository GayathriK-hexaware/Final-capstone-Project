from abc import ABC, abstractmethod
from entity.ai_model import AIModel
from entity.budget import Budget
from entity.department import Department
from entity.prompt_template import PromptTemplate
from entity.tag import Tag
from entity.usage_event import UsageEvent
from entity.user import User
from entity.violation import Violation


class GovernanceService(ABC):
    # FR1: Register departments, users, AI models
    @abstractmethod
    def add_department(self, department: Department) -> int: ...

    @abstractmethod
    def add_user(self, user: User) -> int: ...

    @abstractmethod
    def add_ai_model(self, model: AIModel) -> int: ...

    @abstractmethod
    def get_all_models(self) -> list[AIModel]: ...

    # FR2: Manage prompt templates with tags and approval lifecycle
    @abstractmethod
    def add_tag(self, tag: Tag) -> int: ...

    @abstractmethod
    def create_prompt_template(self, prompt: PromptTemplate) -> int: ...

    @abstractmethod
    def update_prompt_status(self, prompt_id: int, new_status: str) -> None: ...

    @abstractmethod
    def get_all_prompts(self) -> list[PromptTemplate]: ...

    # FR3: Log usage event and calculate cost
    @abstractmethod
    def log_usage(
        self, user_id: int, model_id: int, prompt_id: int, tokens_used: int
    ) -> tuple[UsageEvent, str | None]: ...

    # FR4: Set monthly budget per department
    @abstractmethod
    def set_department_budget(self, budget: Budget) -> int: ...

    @abstractmethod
    def get_budget_status(self, department_id: int, budget_month: str) -> dict: ...

    # FR5: View and resolve policy violations
    @abstractmethod
    def get_open_violations(self) -> list[Violation]: ...

    @abstractmethod
    def resolve_violation(self, violation_id: int, resolution_note: str) -> None: ...

    # Reports R1–R3
    @abstractmethod
    def report_monthly_cost_by_department(self) -> list[dict]: ...

    @abstractmethod
    def report_most_used_prompts(self) -> list[dict]: ...

    @abstractmethod
    def report_violations_by_type(self) -> list[dict]: ...
