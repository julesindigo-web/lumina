"""
Session management service.

Handles session lifecycle, state persistence, and cleanup.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.integrations.firestore import firestore_client
from app.integrations.redis_client import redis_client
from app.models.session import SessionState, SoulActivity, SoulType, SoulState

logger = get_logger(__name__)
settings = get_settings()


class SessionService:
    """
    Service for managing LUMINA sessions.
    
    Provides:
    - Session creation and retrieval
    - State persistence (Redis + Firestore)
    - Soul activity tracking
    - Session cleanup and TTL management
    """

    def __init__(self):
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize service dependencies."""
        await redis_client.initialize()
        await firestore_client.initialize()
        self._initialized = True
        logger.info("SessionService initialized")

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("SessionService not initialized")

    async def create_session(
        self,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> SessionState:
        """
        Create a new session.
        
        Args:
            user_id: Optional user identifier
            metadata: Additional session metadata
            
        Returns:
            New SessionState object
        """
        self._ensure_initialized()
        
        session_id = str(uuid.uuid4())
        
        # Create initial soul activities
        souls = {}
        for soul_type in SoulType:
            activity = SoulActivity(
                soul_type=soul_type,
                state=SoulState.IDLE,
                activity_level=0.0,
            )
            souls[soul_type] = activity
        
        session = SessionState(
            session_id=session_id,
            user_id=user_id,
            souls=souls,
            is_active=True,
            metadata=metadata or {},
        )
        
        # Store in Redis (fast access)
        await redis_client.set_session_state(
            session_id, session, ttl=settings.session_timeout_seconds
        )
        
        # Persist to Firestore (durable storage)
        await firestore_client.create_session(session)
        
        logger.info("Session created", extra={"session_id": session_id, "user_id": user_id})
        return session

    async def get_session(self, session_id: str) -> Optional[SessionState]:
        """
        Retrieve session by ID.
        
        Tries Redis first (cache), falls back to Firestore.
        
        Args:
            session_id: Session identifier
            
        Returns:
            SessionState or None if not found
        """
        self._ensure_initialized()
        
        # Try Redis first
        session = await redis_client.get_session_state(session_id)
        if session:
            return session
        
        # Fall back to Firestore
        session = await firestore_client.get_session(session_id)
        if session:
            # Cache in Redis for future
            await redis_client.set_session_state(session_id, session)
            return session
        
        return None

    async def update_session(self, session: SessionState) -> None:
        """
        Update session state.
        
        Args:
            session: Updated SessionState object
        """
        self._ensure_initialized()
        
        # Update Redis
        await redis_client.set_session_state(
            session.session_id,
            session,
            ttl=settings.session_timeout_seconds,
        )
        
        # Update Firestore (async, don't await to avoid blocking)
        asyncio.create_task(firestore_client.update_session(session))
        
        logger.debug("Session updated", extra={"session_id": session.session_id})

    async def update_soul_activity(
        self,
        session_id: str,
        soul_type: SoulType,
        state: SoulState,
        activity_level: float,
        current_task: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Update a soul's activity state.
        
        Args:
            session_id: Session identifier
            soul_type: Type of soul
            state: New state
            activity_level: Activity level 0-1
            current_task: Optional task description
            metadata: Additional activity metadata
        """
        self._ensure_initialized()
        
        activity = SoulActivity(
            soul_type=soul_type,
            state=state,
            activity_level=activity_level,
            current_task=current_task,
            metadata=metadata or {},
        )
        
        # Update in Redis (atomic)
        await redis_client.update_soul_activity(session_id, soul_type, activity)
        
        # Also update full session in Firestore (async)
        session = await self.get_session(session_id)
        if session:
            session.update_soul(activity)
            asyncio.create_task(firestore_client.update_session(session))
        
        logger.debug(
            "Soul activity updated",
            extra={"session_id": session_id, "soul": soul_type.value, "state": state.value},
        )

    async def connect_soul(
        self,
        session_id: str,
        soul_type: SoulType,
    ) -> None:
        """
        Mark a soul as connected.
        
        Args:
            session_id: Session identifier
            soul_type: Soul type that connected
        """
        self._ensure_initialized()
        
        session = await self.get_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        # Update connection flag
        if soul_type == SoulType.PRESENCE:
            session.presence_connected = True
        elif soul_type == SoulType.CHRONICLE:
            session.chronicle_connected = True
        elif soul_type == SoulType.CONDUCTOR:
            session.conductor_connected = True
        
        # Update soul state
        await self.update_soul_activity(
            session_id,
            soul_type,
            SoulState.IDLE,
            activity_level=0.1,
        )
        
        # Save session
        await self.update_session(session)
        
        logger.info(
            "Soul connected",
            extra={"session_id": session_id, "soul": soul_type.value},
        )

    async def disconnect_soul(
        self,
        session_id: str,
        soul_type: SoulType,
    ) -> None:
        """
        Mark a soul as disconnected.
        
        Args:
            session_id: Session identifier
            soul_type: Soul type that disconnected
        """
        self._ensure_initialized()
        
        session = await self.get_session(session_id)
        if not session:
            return
        
        # Update connection flag
        if soul_type == SoulType.PRESENCE:
            session.presence_connected = False
        elif soul_type == SoulType.CHRONICLE:
            session.chronicle_connected = False
        elif soul_type == SoulType.CONDUCTOR:
            session.conductor_connected = False
        
        # Update soul state
        await self.update_soul_activity(
            session_id,
            soul_type,
            SoulState.OFFLINE,
            activity_level=0.0,
        )
        
        # Save session
        await self.update_session(session)
        
        logger.info(
            "Soul disconnected",
            extra={"session_id": session_id, "soul": soul_type.value},
        )

    async def add_conversation_entry(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Add entry to conversation history.
        
        Args:
            session_id: Session identifier
            role: Who spoke (user, presence, chronicle, conductor)
            content: Text content
            metadata: Additional entry metadata
        """
        self._ensure_initialized()
        
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow(),
            **(metadata or {}),
        }
        
        # Add to Firestore
        await firestore_client.add_conversation_entry(session_id, entry)
        
        # Update session's recent history (keep last 50)
        session = await self.get_session(session_id)
        if session:
            session.conversation_history.append(entry)
            if len(session.conversation_history) > 50:
                session.conversation_history = session.conversation_history[-50:]
            await self.update_session(session)
        
        logger.debug(
            "Conversation entry added",
            extra={"session_id": session_id, "role": role},
        )

    async def add_asset_reference(
        self,
        session_id: str,
        asset_type: str,
        asset_url: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add generated asset reference.
        
        Args:
            session_id: Session identifier
            asset_type: Type of asset (image, audio, video)
            asset_url: URL to asset in Cloud Storage
            metadata: Additional asset metadata
            
        Returns:
            Asset document ID
        """
        self._ensure_initialized()
        
        asset_id = await firestore_client.add_asset_reference(
            session_id, asset_type, asset_url, metadata
        )
        
        # Update session
        session = await self.get_session(session_id)
        if session:
            session.assets_generated.append(asset_url)
            await self.update_session(session)
        
        return asset_id

    async def cleanup_old_sessions(self, older_than_hours: int = 24) -> int:
        """
        Clean up expired sessions.
        
        Args:
            older_than_hours: Delete sessions older than this many hours
            
        Returns:
            Number of sessions deleted
        """
        self._ensure_initialized()
        
        cutoff_time = datetime.utcnow() - timedelta(hours=older_than_hours)
        
        # This would require a Firestore query - simplified for now
        # In production, use Firestore collection group query with TTL
        logger.info("Session cleanup requested", extra={"cutoff": cutoff_time})
        
        return 0

    async def close(self) -> None:
        """Close service connections."""
        await redis_client.close()
        await firestore_client.close()
        self._initialized = False
        logger.info("SessionService closed")


# Global service instance
session_service = SessionService()
