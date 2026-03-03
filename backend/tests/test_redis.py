"""
Tests for Redis client.
"""

import pytest
import json
from datetime import datetime
from unittest.mock import patch, AsyncMock

from app.integrations.redis_client import redis_client
from app.models.session import SessionState, SoulActivity, SoulType, SoulState


class TestRedisClient:
    """Tests for Redis client."""

    @pytest.mark.asyncio
    async def test_initialize(self):
        """Test Redis initialization."""
        with patch("app.integrations.redis_client.redis") as mock_redis:
            mock_client = AsyncMock()
            mock_redis.from_url.return_value = mock_client
            mock_client.ping.return_value = True
            
            await redis_client.initialize()
            
            assert redis_client._initialized is True
            mock_client.ping.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_and_get_session(self):
        """Test setting and getting session state."""
        with patch("app.integrations.redis_client.redis") as mock_redis:
            mock_client = AsyncMock()
            mock_redis.from_url.return_value = mock_client
            mock_client.ping.return_value = True
            
            # Mock get to return JSON
            session = SessionState(session_id="test-123")
            session_json = session.model_dump_json()
            
            async def mock_get(key):
                if key == "session:test-123:state":
                    return session_json
                return None
            
            mock_client.get = mock_get
            
            await redis_client.initialize()
            
            # Set session
            await redis_client.set_session_state("test-123", session, ttl=3600)
            
            mock_client.setex.assert_called_once()
            
            # Get session
            retrieved = await redis_client.get_session_state("test-123")
            
            assert retrieved is not None
            assert retrieved.session_id == "test-123"

    @pytest.mark.asyncio
    async def test_publish_subscribe(self):
        """Test Pub/Sub functionality."""
        with patch("app.integrations.redis_client.redis") as mock_redis:
            mock_client = AsyncMock()
            mock_redis.from_url.return_value = mock_client
            mock_client.ping.return_value = True
            
            # Mock pubsub
            mock_pubsub = AsyncMock()
            mock_client.pubsub.return_value = mock_pubsub
            mock_pubsub.subscribe.return_value = None
            
            await redis_client.initialize()
            
            # Subscribe
            await redis_client.subscribe("test-channel")
            
            mock_pubsub.subscribe.assert_called_with("test-channel")
            
            assert redis_client._pubsub is not None
