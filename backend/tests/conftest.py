"""
Pytest configuration and fixtures.
"""

import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient

# Set test environment
os.environ["APP_ENV"] = "testing"
os.environ["APP_DEBUG"] = "true"
os.environ["GOOGLE_CLOUD_PROJECT"] = "test-project"
os.environ["REDIS_DSN"] = "redis://localhost:6379/1"
os.environ["FIRESTORE_EMULATOR_HOST"] = "localhost:8080"

from app.main import app


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client for testing."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Sync HTTP client for testing."""
    with TestClient(app) as client:
        yield client


@pytest.fixture
def mock_redis(monkeypatch):
    """Mock Redis client."""
    class MockRedis:
        async def ping(self):
            return True
        
        async def get(self, key):
            return None
        
        async def setex(self, key, ttl, value):
            pass
        
        async def eval(self, script, numkeys, *args):
            return 0
    
    monkeypatch.setattr("app.integrations.redis_client.redis_client", MockRedis())
    return MockRedis()


@pytest.fixture
def mock_firestore(monkeypatch):
    """Mock Firestore client."""
    class MockFirestore:
        async def initialize(self):
            pass
        
        async def create_session(self, session):
            return session.session_id
        
        async def get_session(self, session_id):
            return None
        
        async def update_session(self, session):
            pass
        
        async def close(self):
            pass
    
    monkeypatch.setattr("app.integrations.firestore.firestore_client", MockFirestore())
    return MockFirestore()
