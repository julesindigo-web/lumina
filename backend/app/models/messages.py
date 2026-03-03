"""
Message schemas for inter-soul communication via Pub/Sub.

Defines the message formats for presence-events, chronicle-output, and conductor-actions.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ConfigDict


class MessageBase(BaseModel):
    """Base message with common fields."""
    model_config = ConfigDict(extra="allow")

    message_id: str = Field(..., description="Unique message identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    session_id: str = Field(..., description="Session this message belongs to")
    source_soul: str = Field(..., description="Soul that originated this message")


# Presence Messages
class PerceptionObject(BaseModel):
    """Detected object in camera feed."""
    object_id: str
    label: str
    confidence: float = Field(ge=0.0, le=1.0)
    bounding_box: Optional[Dict[str, float]] = None  # {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4}
    tracking_id: Optional[str] = None


class PresenceEvent(MessageBase):
    """Event from PRESENCE soul - what it sees/hears/says."""
    event_type: str = Field(..., description="Type: perception, speech, action")
    
    # Perception
    objects_detected: List[PerceptionObject] = Field(default_factory=list)
    scene_description: Optional[str] = None
    
    # Speech
    transcript: Optional[str] = None
    is_proactive: bool = False  # True if AI spoke without being prompted
    
    # Audio analysis
    audio_energy: Optional[float] = None
    speech_detected: bool = False
    
    # Metadata
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Chronicle Messages
class ChronicleOutput(MessageBase):
    """Multimedia output from CHRONICLE soul."""
    output_type: str = Field(..., description="Type: image, audio, video, text")
    
    # Content
    text_content: Optional[str] = None
    image_prompt: Optional[str] = None
    image_url: Optional[str] = None  # URL to generated image in GCS
    audio_script: Optional[str] = None
    audio_url: Optional[str] = None
    video_plan: Optional[str] = None
    video_url: Optional[str] = None
    
    # Metadata
    generation_time_ms: Optional[int] = None
    model_used: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Conductor Messages
class UIAction(BaseModel):
    """Single UI action to be performed."""
    action_id: str
    action_type: str = Field(..., description="click, type, scroll, navigate, etc.")
    coordinates: Optional[Dict[str, float]] = None  # {"x": 0.5, "y": 0.3} (normalized)
    element_description: Optional[str] = None
    text_input: Optional[str] = None
    url: Optional[str] = None
    
    # Execution state
    status: str = Field("pending", description="pending, executing, completed, failed")
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class ConductorAction(MessageBase):
    """Action plan from CONDUCTOR soul."""
    plan_id: str
    actions: List[UIAction] = Field(default_factory=list)
    
    # Overall status
    status: str = Field("planning", description="planning, executing, completed, failed")
    current_action_index: int = 0
    
    # Context
    user_command: Optional[str] = None
    screen_context: Optional[str] = None
    
    # Metadata
    estimated_duration_seconds: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Cross-soul coordination messages
class CoordinationMessage(MessageBase):
    """Messages for inter-soul coordination."""
    coordination_type: str = Field(..., description="sync, priority, alert, etc.")
    
    # Content
    payload: Dict[str, Any] = Field(default_factory=dict)
    
    # Target
    target_souls: List[str] = Field(default_factory=list)  # Empty = all souls
    
    # Urgency
    priority: int = Field(1, ge=1, le=5, description="1=lowest, 5=highest")
    
    # Response expected?
    requires_ack: bool = False
    ack_timeout_seconds: int = 30
