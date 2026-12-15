from decimal import Decimal


class Budget:
    def __init__(
        self,
        budget_id: int | None = None,
        department_id: int = 0,
        budget_month: str = "",
        limit_amount: Decimal = Decimal("0.00"),
        spent_amount: Decimal = Decimal("0.00"),
    ) -> None:
        self._budget_id = budget_id
        self._department_id = department_id
        self._budget_month = budget_month
        self._limit_amount = limit_amount
        self._spent_amount = spent_amount

    @property
    def budget_id(self) -> int | None:
        return self._budget_id

    @budget_id.setter
    def budget_id(self, value: int | None) -> None:
        self._budget_id = value

    @property
    def department_id(self) -> int:
        return self._department_id

    @department_id.setter
    def department_id(self, value: int) -> None:
        self._department_id = value

    @property
    def budget_month(self) -> str:
        return self._budget_month

    @budget_month.setter
    def budget_month(self, value: str) -> None:
        self._budget_month = value

    @property
    def limit_amount(self) -> Decimal:
        return self._limit_amount

    @limit_amount.setter
    def limit_amount(self, value: Decimal) -> None:
        self._limit_amount = value

    @property
    def spent_amount(self) -> Decimal:
        return self._spent_amount

    @spent_amount.setter
    def spent_amount(self, value: Decimal) -> None:
        self._spent_amount = value
