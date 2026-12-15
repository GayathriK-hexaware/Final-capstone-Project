class User:
    def __init__(
        self,
        user_id: int | None = None,
        department_id: int = 0,
        name: str = "",
        email: str = "",
        role: str = "Employee",
    ) -> None:
        self._user_id = user_id
        self._department_id = department_id
        self._name = name
        self._email = email
        self._role = role

    @property
    def user_id(self) -> int | None:
        return self._user_id

    @user_id.setter
    def user_id(self, value: int | None) -> None:
        self._user_id = value

    @property
    def department_id(self) -> int:
        return self._department_id

    @department_id.setter
    def department_id(self, value: int) -> None:
        self._department_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = value

    @property
    def role(self) -> str:
        return self._role

    @role.setter
    def role(self, value: str) -> None:
        self._role = value
