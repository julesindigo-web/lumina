"""
Session and state management models.

Defines data structures for session state, soul activity, and user context.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ConfigDict


class SoulType(str, Enum):
    """The three souls of LUMINA."""
    PRESENCE = "presence"
    CHRONICLE = "chronicle"
    CONDUCTOR = "conductor"


class SoulState(str, Enum):
    """Activity state of a soul."""
    ACTIVE = "active"      # Currently processing/thinking
    IDLE = "idle"          # Waiting for input
    SPEAKING = "speaking"  # PRESENCE: currently talking
    GENERATING = "generating"  # CHRONICLE: creating content
    EXECUTING = "executing"  # CONDUCTOR: performing action
    ERROR = "error"        # Soul encountered an error
    OFFLINE = "offline"    # Soul not connected


class SoulActivity(BaseModel):
    """Real-time activity state of a soul."""
    model_config = ConfigDict(extra="allow")

    soul_type: SoulType
    state: SoulState
    activity_level: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Activity level 0-1, drives UI animations"
    )
    current_task: Optional[str] = None
    last_update: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SessionState(BaseModel):
    """Complete state of a LUMINA session."""
    model_config = ConfigDict(extra="allow")

    session_id: str = Field(..., description="Unique session identifier")
    user_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    # Soul states
    souls: Dict[SoulType, SoulActivity] = Field(default_factory=dict)

    # Connection state
    presence_connected: bool = False
    chronicle_connected: bool = False
    conductor_connected: bool = False

    # Session context
    camera_permission: bool = False
    microphone_permission: bool = False
    screen_permission: bool = False

    # Conversation history (limited to last 50 exchanges)
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)

    # Generated assets
    assets_generated: List[str] = Field(default_factory=list)

    def update_soul(self, soul: SoulActivity) -> None:
        """Update a soul's activity state."""
        self.souls[soul.soul_type] = soul
        self.updated_at = datetime.utcnow()

    def get_active_souls(self) -> List[SoulType]:
        """Get list of currently active souls."""
        return [
            soul_type
            for soul_type, activity in self.souls.items()
            if activity.state in {SoulState.ACTIVE, SoulState.SPEAKING, SoulState.GENERATING, SoulState.EXECUTING}
        ]

    def calculate_overall_activity(self) -> float:
        """Calculate overall session activity level (0-1)."""
        if not self.souls:
            return 0.0
        return sum(s.activity_level for s in self.souls.values()) / len(self.souls)
