from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Values come from environment variables."""

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "nexus"
    db_user: str = "nexus_user"
    db_password: SecretStr = SecretStr("")


settings = Settings()
