import os

# Tests use a throwaway SQLite file, so no PostgreSQL is needed to run them.
# This must be set BEFORE the app is imported.
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    # Fresh empty tables for every test -> tests do not depend on each other.
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return TestClient(app)


@pytest.fixture()
def sample(client):
    """A ready sample, created through the API."""
    response = client.post(
        "/samples",
        json={"code": "S-001", "name": "Tap water", "material": "water"},
    )
    return response.json()
