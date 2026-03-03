"""
Firestore client for persistent session and user data storage.
"""

import logging
from typing import Any, Dict, List, Optional

from google.cloud import firestore
from google.cloud.firestore import AsyncClient, AsyncDocumentReference
from google.cloud.firestore_v1 import transactional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.models.session import SessionState

logger = get_logger(__name__)
settings = get_settings()


class FirestoreClient:
    """
    Async Firestore client for LUMINA.
    
    Handles:
    - Session documents
    - User profiles
    - Generated assets metadata
    - Conversation history
    """

    def __init__(self):
        self._client: Optional[AsyncClient] = None
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize Firestore client."""
        if self._initialized:
            return
        
        logger.info("Initializing Firestore client")
        
        # Use emulator if configured
        if settings.firestore_emulator_host:
            self._client = await AsyncClient(
                project=settings.google_cloud_project,
                client_options={"api_endpoint": settings.firestore_emulator_host}
            )
        else:
            # Use default credentials
            self._client = await AsyncClient(project=settings.google_cloud_project)
        
        self._initialized = True
        logger.info("Firestore client initialized")

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Firestore client not initialized. Call initialize() first.")

    async def create_session(self, session: SessionState) -> str:
        """
        Create a new session document.
        
        Args:
            session: SessionState object
            
        Returns:
            Session ID
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("sessions").document(session.session_id)
        await doc_ref.set(session.model_dump())
        
        logger.info("Session created", extra={"session_id": session.session_id})
        return session.session_id

    async def get_session(self, session_id: str) -> Optional[SessionState]:
        """
        Retrieve session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            SessionState or None if not found
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("sessions").document(session_id)
        doc = await doc_ref.get()
        
        if not doc.exists:
            return None
        
        data = doc.to_dict()
        return SessionState(**data)

    async def update_session(self, session: SessionState) -> None:
        """
        Update existing session.
        
        Args:
            session: Updated SessionState object
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("sessions").document(session.session_id)
        await doc_ref.update(session.model_dump())
        
        logger.debug("Session updated", extra={"session_id": session.session_id})

    async def delete_session(self, session_id: str) -> None:
        """
        Delete session document.
        
        Args:
            session_id: Session identifier
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("sessions").document(session_id)
        await doc_ref.delete()
        
        logger.info("Session deleted", extra={"session_id": session_id})

    async def add_conversation_entry(
        self,
        session_id: str,
        entry: Dict[str, Any],
    ) -> None:
        """
        Add entry to conversation history.
        
        Args:
            session_id: Session identifier
            entry: Conversation entry (role, content, timestamp, etc.)
        """
        self._ensure_initialized()
        
        history_ref = self._client.collection("sessions").document(session_id).collection("history")
        await history_ref.add(entry)
        
        logger.debug("Conversation entry added", extra={"session_id": session_id})

    async def get_conversation_history(
        self,
        session_id: str,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve conversation history for session.
        
        Args:
            session_id: Session identifier
            limit: Maximum number of entries to return
            
        Returns:
            List of conversation entries ordered by timestamp
        """
        self._ensure_initialized()
        
        history_ref = (
            self._client.collection("sessions")
            .document(session_id)
            .collection("history")
        )
        
        query = history_ref.order_by("timestamp", direction="DESCENDING").limit(limit)
        docs = await query.get()
        
        entries = [doc.to_dict() for doc in docs]
        entries.reverse()  # Oldest first
        
        return entries

    async def add_asset_reference(
        self,
        session_id: str,
        asset_type: str,
        asset_url: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add generated asset reference to session.
        
        Args:
            session_id: Session identifier
            asset_type: Type of asset (image, audio, video)
            asset_url: GCS URL to asset
            metadata: Additional asset metadata
            
        Returns:
            Asset document ID
        """
        self._ensure_initialized()
        
        assets_ref = self._client.collection("sessions").document(session_id).collection("assets")
        
        asset_data = {
            "type": asset_type,
            "url": asset_url,
            "created_at": firestore.SERVER_TIMESTAMP,
            **(metadata or {}),
        }
        
        doc_ref = await assets_ref.add(asset_data)
        logger.info("Asset reference added", extra={"session_id": session_id, "asset_type": asset_type})
        
        return doc_ref.id

    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get user profile by ID.
        
        Args:
            user_id: User identifier
            
        Returns:
            User profile dict or None
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("users").document(user_id)
        doc = await doc_ref.get()
        
        if not doc.exists:
            return None
        
        return doc.to_dict()

    async def create_or_update_user_profile(
        self,
        user_id: str,
        profile_data: Dict[str, Any],
    ) -> None:
        """
        Create or update user profile.
        
        Args:
            user_id: User identifier
            profile_data: Profile data to store
        """
        self._ensure_initialized()
        
        doc_ref = self._client.collection("users").document(user_id)
        await doc_ref.set(profile_data, merge=True)
        
        logger.info("User profile updated", extra={"user_id": user_id})

    async def close(self) -> None:
        """Close Firestore client."""
        if self._client:
            await self._client.close()
            self._client = None
            self._initialized = False
            logger.info("Firestore client closed")


# Global client instance
firestore_client = FirestoreClient()
