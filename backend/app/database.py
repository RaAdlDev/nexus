from collections.abc import Iterator

from sqlalchemy import URL, create_engine, text
from sqlalchemy.orm import Session

from app.config import settings


url = URL.create(
    "postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)

engine = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def check_database() -> None:
    """Raise an exception if the database cannot answer a query."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def get_db() -> Iterator[Session]:
    with Session(engine) as session:
        yield session

