# entity/ai_model.py
from decimal import Decimal


class AIModel:
    def __init__(
        self,
        model_id: int | None = None,
        name: str = "",
        price_per_1k_tokens: Decimal = Decimal("0.0000"),
        is_approved: bool = False,
    ) -> None:
        self._model_id = model_id
        self._name = name
        self._price_per_1k_tokens = price_per_1k_tokens
        self._is_approved = is_approved

    @property
    def model_id(self) -> int | None:
        return self._model_id

    @model_id.setter
    def model_id(self, value: int | None) -> None:
        self._model_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def price_per_1k_tokens(self) -> Decimal:
        return self._price_per_1k_tokens

    @price_per_1k_tokens.setter
    def price_per_1k_tokens(self, value: Decimal) -> None:
        self._price_per_1k_tokens = value

    @property
    def is_approved(self) -> bool:
        return self._is_approved

    @is_approved.setter
    def is_approved(self, value: bool) -> None:
        self._is_approved = value
