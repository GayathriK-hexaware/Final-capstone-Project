from datetime import datetime


class Violation:
    def __init__(
        self,
        violation_id: int | None = None,
        event_id: int | None = None,
        department_id: int = 0,
        violation_type: str = "",
        status: str = "Open",
        resolution_note: str | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self._violation_id = violation_id
        self._event_id = event_id
        self._department_id = department_id
        self._violation_type = violation_type
        self._status = status
        self._resolution_note = resolution_note
        self._created_at = created_at

    @property
    def violation_id(self) -> int | None:
        return self._violation_id

    @violation_id.setter
    def violation_id(self, value: int | None) -> None:
        self._violation_id = value

    @property
    def event_id(self) -> int | None:
        return self._event_id

    @event_id.setter
    def event_id(self, value: int | None) -> None:
        self._event_id = value

    @property
    def department_id(self) -> int:
        return self._department_id

    @department_id.setter
    def department_id(self, value: int) -> None:
        self._department_id = value

    @property
    def violation_type(self) -> str:
        return self._violation_type

    @violation_type.setter
    def violation_type(self, value: str) -> None:
        self._violation_type = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def resolution_note(self) -> str | None:
        return self._resolution_note

    @resolution_note.setter
    def resolution_note(self, value: str | None) -> None:
        self._resolution_note = value

    @property
    def created_at(self) -> datetime | None:
        return self._created_at

    @created_at.setter
    def created_at(self, value: datetime | None) -> None:
        self._created_at = value
