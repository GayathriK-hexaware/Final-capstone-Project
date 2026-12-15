class Tag:
    def __init__(
        self,
        tag_id: int | None = None,
        name: str = "",
    ) -> None:
        self._tag_id = tag_id
        self._name = name

    @property
    def tag_id(self) -> int | None:
        return self._tag_id

    @tag_id.setter
    def tag_id(self, value: int | None) -> None:
        self._tag_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value
