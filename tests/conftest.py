import os

os.environ["GEMINI_MOCK"] = "1"
os.environ["HOST_KEY"] = "test-host-key"

import pytest
from fastapi.testclient import TestClient

from app import config, main

config.HOST_KEY = "test-host-key"
H = {"X-Host-Key": "test-host-key"}


@pytest.fixture
def client():
    main.reset_room()
    with TestClient(main.app) as c:
        yield c
    main.reset_room()
