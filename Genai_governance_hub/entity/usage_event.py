# entity/usage_event.py
from datetime import datetime
from decimal import Decimal


class UsageEvent:
    def __init__(
        self,
        event_id: int | None = None,
        user_id: int = 0,
        department_id: int = 0,
        model_id: int = 0,
        prompt_id: int = 0,
        tokens_used: int = 0,
        cost_amount: Decimal = Decimal("0.0000"),
        event_time: datetime | None = None,
    ) -> None:
        self._event_id = event_id
        self._user_id = user_id
        self._department_id = department_id
        self._model_id = model_id
        self._prompt_id = prompt_id
        self._tokens_used = tokens_used
        self._cost_amount = cost_amount
        self._event_time = event_time

    @property
    def event_id(self) -> int | None:
        return self._event_id

    @event_id.setter
    def event_id(self, value: int | None) -> None:
        self._event_id = value

    @property
    def user_id(self) -> int:
        return self._user_id

    @user_id.setter
    def user_id(self, value: int) -> None:
        self._user_id = value

    @property
    def department_id(self) -> int:
        return self._department_id

    @department_id.setter
    def department_id(self, value: int) -> None:
        self._department_id = value

    @property
    def model_id(self) -> int:
        return self._model_id

    @model_id.setter
    def model_id(self, value: int) -> None:
        self._model_id = value

    @property
    def prompt_id(self) -> int:
        return self._prompt_id

    @prompt_id.setter
    def prompt_id(self, value: int) -> None:
        self._prompt_id = value

    @property
    def tokens_used(self) -> int:
        return self._tokens_used

    @tokens_used.setter
    def tokens_used(self, value: int) -> None:
        self._tokens_used = value

    @property
    def cost_amount(self) -> Decimal:
        return self._cost_amount

    @cost_amount.setter
    def cost_amount(self, value: Decimal) -> None:
        self._cost_amount = value

    @property
    def event_time(self) -> datetime | None:
        return self._event_time

    @event_time.setter
    def event_time(self, value: datetime | None) -> None:
        self._event_time = value
