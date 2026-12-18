import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import db_session
from app.main import app
from app.repositories.database import Base


@pytest.fixture
def test_session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    try:
        yield factory
    finally:
        engine.dispose()


@pytest.fixture
def test_client(test_session_factory, monkeypatch):
    from app.api.routes import analysis

    monkeypatch.setattr(analysis, "SessionLocal", test_session_factory)

    def override_db_session():
        db = test_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[db_session] = override_db_session
    try:
        with TestClient(app) as bootstrap_client:
            response = bootstrap_client.post("/api/v1/auth/demo")
        response.raise_for_status()
        token = response.json()["access_token"]
        with TestClient(
            app,
            headers={"Authorization": f"Bearer {token}"},
        ) as client:
            yield client
    finally:
        app.dependency_overrides.pop(db_session, None)
