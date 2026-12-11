import atexit
import os
from pathlib import Path
from tempfile import TemporaryDirectory

# Keep tests separate from the operator's database, encryption key and media.
sandbox = TemporaryDirectory(prefix="tok-test-")
atexit.register(sandbox.cleanup)
os.environ["DATA_DIR"] = sandbox.name
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(sandbox.name) / "test.db")
os.environ["REDIS_URL"] = "memory://"
os.environ["APP_ENV"] = "development"
os.environ["STUDIO_KEY"] = ""
os.environ["STUDIO_PASSWORD"] = ""
os.environ["APP_ORIGIN"] = ""
os.environ["STUDIO_ORIGIN_SECRET"] = ""

import pytest
from fastapi.testclient import TestClient

from app.config import engine
from app.main import app
from app.models import Base


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:
        yield test_client
