class Department:
    def __init__(
        self,
        department_id: int | None = None,
        name: str = "",
    ) -> None:
        self._department_id = department_id
        self._name = name

    @property
    def department_id(self) -> int | None:
        return self._department_id

    @department_id.setter
    def department_id(self, value: int | None) -> None:
        self._department_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value
