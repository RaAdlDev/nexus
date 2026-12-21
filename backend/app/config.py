from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "nexus"
    db_user: str = "nexus_user"
    db_password: SecretStr = SecretStr("")

    jwt_secret: SecretStr = Field(min_length=32)
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    cookie_secure: bool = False  # must be True in production (HTTPS)


settings = Settings()
