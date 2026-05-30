from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tts_server.app import create_app
from tts_server.config import Settings


@pytest.fixture(scope="session")
def settings(tmp_path_factory) -> Settings:
    output_dir = tmp_path_factory.mktemp("tts_outputs")
    return Settings(
        host="127.0.0.1",
        port=8001,
        debug=True,
        environment="test",
        provider="vieneu",
        max_text_length=5000,
        output_dir=output_dir,
    )


@pytest.fixture(scope="session")
def client(settings: Settings) -> TestClient:
    app = create_app(settings)
    return TestClient(app)
