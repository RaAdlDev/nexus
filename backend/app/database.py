from sqlalchemy import URL, create_engine, text

from app.config import settings

# URL.create handles passwords containing characters such as @ or /.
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
