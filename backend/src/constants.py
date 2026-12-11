from enum import StrEnum


class Environment(StrEnum):
    LOCAL = "local"
    STAGING = "staging"
    PRODUCTION = "production"

    @property
    def shows_docs(self) -> bool:
        return self in (Environment.LOCAL, Environment.STAGING)
