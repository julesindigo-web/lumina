"""
Tests for SessionService.
"""

import pytest
from datetime import datetime

from app.models.session import SessionState, SoulActivity, SoulType, SoulState
from app.services.session_service import session_service


class TestSessionService:
    """Tests for SessionService."""

    @pytest.mark.asyncio
    async def test_create_session(self, mock_redis, mock_firestore):
        """Test creating a new session."""
        # Initialize service
        await session_service.initialize()
        
        # Create session
        session = await session_service.create_session(user_id="user-123")
        
        assert session.session_id is not None
        assert session.user_id == "user-123"
        assert session.is_active is True
        assert len(session.souls) == 3
        
        # All souls should be idle initially
        for soul_type, activity in session.souls.items():
            assert activity.state == SoulState.IDLE
            assert activity.activity_level == 0.0

    @pytest.mark.asyncio
    async def test_update_soul_activity(self, mock_redis, mock_firestore):
        """Test updating soul activity."""
        await session_service.initialize()
        
        session = await session_service.create_session()
        
        # Update PRESENCE activity
        await session_service.update_soul_activity(
            session.session_id,
            SoulType.PRESENCE,
            SoulState.SPEAKING,
            activity_level=0.8,
            current_task="Speaking...",
        )
        
        # Retrieve updated session
        updated = await session_service.get_session(session.session_id)
        assert updated.souls[SoulType.PRESENCE].state == SoulState.SPEAKING
        assert updated.souls[SoulType.PRESENCE].activity_level == 0.8
        assert updated.souls[SoulType.PRESENCE].current_task == "Speaking..."

    @pytest.mark.asyncio
    async def test_connect_disconnect_soul(self, mock_redis, mock_firestore):
        """Test soul connection and disconnection."""
        await session_service.initialize()
        
        session = await session_service.create_session()
        
        # Connect PRESENCE
        await session_service.connect_soul(session.session_id, SoulType.PRESENCE)
        updated = await session_service.get_session(session.session_id)
        assert updated.presence_connected is True
        
        # Disconnect PRESENCE
        await session_service.disconnect_soul(session.session_id, SoulType.PRESENCE)
        updated = await session_service.get_session(session.session_id)
        assert updated.presence_connected is False
        assert updated.souls[SoulType.PRESENCE].state == SoulState.OFFLINE

    @pytest.mark.asyncio
    async def test_add_conversation_entry(self, mock_redis, mock_firestore):
        """Test adding conversation entries."""
        await session_service.initialize()
        
        session = await session_service.create_session()
        
        # Add entry
        await session_service.add_conversation_entry(
            session.session_id,
            role="user",
            content="Hello LUMINA",
        )
        
        # Check history
        history = await session_service.get_conversation_history(session.session_id)
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Hello LUMINA"
