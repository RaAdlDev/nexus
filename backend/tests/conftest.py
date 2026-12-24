import os


os.environ["DB_NAME"] = "nexus_test"
os.environ.setdefault("JWT_SECRET", "test-only-secret-that-is-at-least-32-characters")

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.database import engine, url
from app.main import app
from app.models import Base

alembic_config = Config(os.path.join(os.path.dirname(__file__), "..", "alembic.ini"))


@pytest.fixture(scope="session")
def database():

    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        if not connection.scalar(text("SELECT 1 FROM pg_database WHERE datname = 'nexus_test'")):
            connection.execute(text("CREATE DATABASE nexus_test"))
    admin.dispose()
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    command.upgrade(alembic_config, "head")


@pytest.fixture
def clean_db(database):
    with engine.begin() as connection:
        tables = ", ".join(Base.metadata.tables)
        connection.execute(text(f"TRUNCATE {tables} CASCADE"))


@pytest.fixture
def db(clean_db):
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(clean_db):
    return TestClient(app)