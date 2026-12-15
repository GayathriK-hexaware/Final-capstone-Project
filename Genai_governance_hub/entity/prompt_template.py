class PromptTemplate:
    def __init__(
        self,
        prompt_id: int | None = None,
        title: str = "",
        body: str = "",
        status: str = "Draft",
        author_id: int = 0,
        tag_ids: list[int] | None = None,
    ) -> None:
        self._prompt_id = prompt_id
        self._title = title
        self._body = body
        self._status = status
        self._author_id = author_id
        self._tag_ids = list(tag_ids) if tag_ids is not None else []

    @property
    def prompt_id(self) -> int | None:
        return self._prompt_id

    @prompt_id.setter
    def prompt_id(self, value: int | None) -> None:
        self._prompt_id = value

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = value

    @property
    def body(self) -> str:
        return self._body

    @body.setter
    def body(self, value: str) -> None:
        self._body = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def author_id(self) -> int:
        return self._author_id

    @author_id.setter
    def author_id(self, value: int) -> None:
        self._author_id = value

    @property
    def tag_ids(self) -> list[int]:
        return self._tag_ids

    @tag_ids.setter
    def tag_ids(self, value: list[int]) -> None:
        self._tag_ids = list(value)
