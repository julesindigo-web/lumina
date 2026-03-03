"""
Tests for data models.
"""

import pytest
from datetime import datetime

from app.models.session import SessionState, SoulActivity, SoulType, SoulState
from app.models.messages import PresenceEvent, ChronicleOutput, ConductorAction


class TestSoulType:
    """Tests for SoulType enum."""

    def test_values(self):
        """Test all soul types are defined."""
        assert SoulType.PRESENCE == "presence"
        assert SoulType.CHRONICLE == "chronicle"
        assert SoulType.CONDUCTOR == "conductor"


class TestSoulState:
    """Tests for SoulState enum."""

    def test_values(self):
        """Test all soul states are defined."""
        assert SoulState.ACTIVE == "active"
        assert SoulState.IDLE == "idle"
        assert SoulState.SPEAKING == "speaking"
        assert SoulState.GENERATING == "generating"
        assert SoulState.EXECUTING == "executing"
        assert SoulState.ERROR == "error"
        assert SoulState.OFFLINE == "offline"


class TestSoulActivity:
    """Tests for SoulActivity model."""

    def test_create_activity(self):
        """Test creating a soul activity."""
        activity = SoulActivity(
            soul_type=SoulType.PRESENCE,
            state=SoulState.ACTIVE,
            activity_level=0.5,
        )
        
        assert activity.soul_type == SoulType.PRESENCE
        assert activity.state == SoulState.ACTIVE
        assert activity.activity_level == 0.5
        assert activity.current_task is None
        assert isinstance(activity.last_update, datetime)

    def test_activity_level_bounds(self):
        """Test activity level is bounded 0-1."""
        with pytest.raises(ValueError):
            SoulActivity(
                soul_type=SoulType.PRESENCE,
                state=SoulState.IDLE,
                activity_level=1.5,  # Should fail
            )


class TestSessionState:
    """Tests for SessionState model."""

    def test_create_session(self):
        """Test creating a session."""
        session = SessionState(session_id="test-123")
        
        assert session.session_id == "test-123"
        assert session.is_active is True
        assert len(session.souls) == 3  # All souls initialized
        assert SoulType.PRESENCE in session.souls
        assert SoulType.CHRONICLE in session.souls
        assert SoulType.CONDUCTOR in session.souls

    def test_update_soul(self):
        """Test updating soul activity."""
        session = SessionState(session_id="test-123")
        
        activity = SoulActivity(
            soul_type=SoulType.PRESENCE,
            state=SoulState.SPEAKING,
            activity_level=0.9,
        )
        
        session.update_soul(activity)
        
        assert session.souls[SoulType.PRESENCE].state == SoulState.SPEAKING
        assert session.souls[SoulType.PRESENCE].activity_level == 0.9

    def test_get_active_souls(self):
        """Test getting list of active souls."""
        session = SessionState(session_id="test-123")
        
        # Set PRESENCE and CHRONICLE active, CONDUCTOR idle
        session.update_soul(SoulActivity(
            soul_type=SoulType.PRESENCE,
            state=SoulState.ACTIVE,
            activity_level=0.5,
        ))
        session.update_soul(SoulActivity(
            soul_type=SoulType.CHRONICLE,
            state=SoulState.GENERATING,
            activity_level=0.8,
        ))
        session.update_soul(SoulActivity(
            soul_type=SoulType.CONDUCTOR,
            state=SoulState.IDLE,
            activity_level=0.1,
        ))
        
        active = session.get_active_souls()
        assert SoulType.PRESENCE in active
        assert SoulType.CHRONICLE in active
        assert SoulType.CONDUCTOR not in active

    def test_calculate_overall_activity(self):
        """Test overall activity calculation."""
        session = SessionState(session_id="test-123")
        
        session.update_soul(SoulActivity(
            soul_type=SoulType.PRESENCE,
            state=SoulState.ACTIVE,
            activity_level=0.5,
        ))
        session.update_soul(SoulActivity(
            soul_type=SoulType.CHRONICLE,
            state=SoulState.IDLE,
            activity_level=0.2,
        ))
        session.update_soul(SoulActivity(
            soul_type=SoulType.CONDUCTOR,
            state=SoulState.IDLE,
            activity_level=0.1,
        ))
        
        overall = session.calculate_overall_activity()
        assert overall == pytest.approx((0.5 + 0.2 + 0.1) / 3)


class TestPresenceEvent:
    """Tests for PresenceEvent model."""

    def test_create_event(self):
        """Test creating a presence event."""
        event = PresenceEvent(
            message_id="msg-123",
            session_id="session-123",
            source_soul="presence",
            event_type="speech",
            transcript="Hello, I see you're cooking.",
            is_proactive=True,
        )
        
        assert event.message_id == "msg-123"
        assert event.event_type == "speech"
        assert event.transcript == "Hello, I see you're cooking."
        assert event.is_proactive is True


class TestChronicleOutput:
    """Tests for ChronicleOutput model."""

    def test_create_output(self):
        """Test creating chronicle output."""
        output = ChronicleOutput(
            message_id="msg-456",
            session_id="session-123",
            source_soul="chronicle",
            output_type="multimedia",
            text_content="Recipe card content",
            image_url="https://storage.googleapis.com/...",
            audio_url="https://storage.googleapis.com/...",
        )
        
        assert output.output_type == "multimedia"
        assert output.text_content == "Recipe card content"
        assert output.image_url is not None


class TestConductorAction:
    """Tests for ConductorAction model."""

    def test_create_action_plan(self):
        """Test creating conductor action plan."""
        from app.models.messages import UIAction
        
        action = UIAction(
            action_id="action-1",
            action_type="click",
            coordinates={"x": 0.5, "y": 0.3},
            element_description="Submit button",
        )
        
        plan = ConductorAction(
            message_id="msg-789",
            session_id="session-123",
            source_soul="conductor",
            plan_id="plan-123",
            actions=[action],
            status="planning",
        )
        
        assert plan.plan_id == "plan-123"
        assert len(plan.actions) == 1
        assert plan.actions[0].action_type == "click"
