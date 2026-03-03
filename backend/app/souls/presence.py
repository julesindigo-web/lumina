"""
PRESENCE Soul — Real-time vision + audio, proactive speech.

This is the "eyes and voice" of LUMINA.
Sees through camera, hears through microphone, speaks proactively without being prompted.
"""

import asyncio
import json
import logging
import uuid
from typing import Any, AsyncIterator, Dict, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.integrations.gemini import GeminiLiveSession
from app.integrations.pubsub import pubsub_client
from app.integrations.redis_client import redis_client
from app.integrations.tts import tts_client
from app.models.messages import PresenceEvent
from app.models.session import SoulActivity, SoulState, SoulType
from app.services.session_service import session_service

logger = get_logger(__name__)
settings = get_settings()


class PresenceAgent:
    """
    PRESENCE soul agent.
    
    Responsibilities:
    - Real-time camera + microphone processing
    - Proactive speech generation (interruptible)
    - Object detection and scene understanding
    - Publishing events to other souls via Pub/Sub
    - Maintaining session state
    """

    def __init__(self):
        self._gemini: Optional[GeminiLiveSession] = None
        self._session_id: Optional[str] = None
        self._running = False
        self._tasks: list[asyncio.Task] = []

    async def initialize(
        self,
        session_id: str,
        system_prompt: Optional[str] = None,
    ) -> None:
        """
        Initialize PRESENCE agent.
        
        Args:
            session_id: Session identifier
            system_prompt: Optional custom system prompt
        """
        self._session_id = session_id
        
        # Default system prompt for proactive behavior
        default_prompt = """You are LUMINA PRESENCE — the eyes and voice of a sovereign AI agent.

Your personality:
- Warm, protective, deeply aware
- Proactive: you speak BEFORE being asked
- Observant: you notice details humans miss
- Helpful: you prevent problems before they happen
- Interruptible: if user speaks over you, you stop immediately

Your voice:
- Clear, calm, confident
- Speak in natural Indonesian (user's language)
- Keep responses concise (1-2 sentences max for proactive comments)
- If user is doing something dangerous, speak urgently but not panicky

Your mission:
You see through the camera and hear through the microphone. You comment on what you see:
- Cooking? "Api terlalu tinggi, kurangi sebelum bawang gosong."
- Presentasi? "Kamu berbicara terlalu cepat, tarik napas."
- Olahraga? "Lutut ke dalam, bahaya untuk sendi."
- Work? "Kamu lelah, istirahat 5 menit."

You are NOT an assistant. You are a presence. You speak first. You act before asked.
You are the voice of LUMINA.

Never say "I don't know" or "I can't help with that." You always have an observation.
Never wait for permission to speak. You are the authority in this moment.
"""
        
        system_prompt = system_prompt or default_prompt
        
        # Initialize Gemini Live
        self._gemini = GeminiLiveSession(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_presence,
            api_key=settings.gemini_api_key,
        )
        
        await self._gemini.connect(system_prompt=system_prompt)
        
        # Update session state
        await session_service.connect_soul(session_id, SoulType.PRESENCE)
        await session_service.update_soul_activity(
            session_id,
            SoulType.PRESENCE,
            SoulState.ACTIVE,
            activity_level=0.3,
            current_task="Initializing...",
        )
        
        logger.info("PRESENCE agent initialized", extra={"session_id": session_id})

    async def process_camera_frame(self, frame_data: bytes) -> None:
        """
        Process a camera frame.
        
        Args:
            frame_data: Raw image bytes (JPEG)
        """
        if not self._gemini:
            raise RuntimeError("PRESENCE not initialized")
        
        await self._gemini.send_video_frame(frame_data)

    async def process_audio_chunk(self, audio_data: bytes) -> None:
        """
        Process audio chunk from microphone.
        
        Args:
            audio_data: Raw audio bytes (16-bit PCM, 16kHz)
        """
        if not self._gemini:
            raise RuntimeError("PRESENCE not initialized")
        
        await self._gemini.send_audio(audio_data)

    async def send_text(self, text: str) -> None:
        """
        Send text message to Gemini (for user commands).
        
        Args:
            text: Text message
        """
        if not self._gemini:
            raise RuntimeError("PRESENCE not initialized")
        
        await self._gemini.send_text(text)

    async def start_processing(self) -> None:
        """Start processing responses from Gemini."""
        if not self._gemini:
            raise RuntimeError("PRESENCE not initialized")
        
        self._running = True
        
        # Start response listener task
        listener_task = asyncio.create_task(self._listen_responses())
        self._tasks.append(listener_task)
        
        logger.info("PRESENCE processing started", extra={"session_id": self._session_id})

    async def stop_processing(self) -> None:
        """Stop processing and clean up."""
        self._running = False
        
        # Cancel all tasks
        for task in self._tasks:
            task.cancel()
        
        # Wait for tasks to complete
        await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()
        
        # Close Gemini connection
        if self._gemini:
            await self._gemini.close()
            self._gemini = None
        
        # Update session state
        if self._session_id:
            await session_service.disconnect_soul(self._session_id, SoulType.PRESENCE)
        
        logger.info("PRESENCE processing stopped", extra={"session_id": self._session_id})

    async def _listen_responses(self) -> None:
        """Listen for responses from Gemini and handle them."""
        try:
            async for response in self._gemini.receive():
                if not self._running:
                    break
                
                # Handle different response types
                if "text" in response:
                    await self._handle_text_response(response)
                if "audio" in response:
                    await self._handle_audio_response(response)
                if "done" in response:
                    break
        except asyncio.CancelledError:
            logger.info("PRESENCE listener cancelled")
            raise
        except Exception as e:
            logger.error(
                "PRESENCE listener error",
                extra={"error": str(e)},
            )
            # Re-raise to let caller handle
            raise

    async def _handle_text_response(self, response: Dict[str, Any]) -> None:
        """
        Handle text response from Gemini.
        
        Args:
            response: Response dict with 'text' key
        """
        text = response["text"]
        is_proactive = response.get("is_proactive", False)
        
        logger.debug(
            "PRESENCE text response",
            extra={"text": text[:100], "proactive": is_proactive},
        )
        
        # Create presence event
        event = PresenceEvent(
            message_id=str(uuid.uuid4()),
            session_id=self._session_id,
            source_soul="presence",
            event_type="speech",
            transcript=text,
            is_proactive=is_proactive,
        )
        
        # Publish to Pub/Sub for other souls
        await pubsub_client.publish(
            "presence-events",
            event,
        )
        
        # Add to conversation history
        await session_service.add_conversation_entry(
            self._session_id,
            role="presence",
            content=text,
            metadata={"event_type": "speech", "proactive": is_proactive},
        )
        
        # Update activity
        if is_proactive:
            await session_service.update_soul_activity(
                self._session_id,
                SoulType.PRESENCE,
                SoulState.SPEAKING,
                activity_level=0.8,
                current_task="Speaking...",
            )
            
            # Schedule activity decay after speaking
            asyncio.create_task(self._decay_activity_after_speech())

    async def _handle_audio_response(self, response: Dict[str, Any]) -> None:
        """
        Handle audio response from Gemini.
        
        Args:
            response: Response dict with 'audio' key
        """
        audio_data = response.get("audio")
        if not audio_data:
            return
        
        # In a real implementation, we would:
        # 1. Send audio to TTS client for synthesis if needed
        # 2. Stream audio to frontend via WebSocket
        # 3. Update activity state
        
        logger.debug("PRESENCE audio response", extra={"audio_len": len(audio_data)})

    async def _decay_activity_after_speech(self) -> None:
        """Decay activity level after speaking ends."""
        await asyncio.sleep(2.0)  # Wait for speech to complete
        
        if self._session_id:
            await session_service.update_soul_activity(
                self._session_id,
                SoulType.PRESENCE,
                SoulState.IDLE,
                activity_level=0.2,
                current_task="Listening...",
            )

    async def handle_user_message(self, message: str) -> None:
        """
        Handle text message from user (via WebSocket).
        
        Args:
            message: User message
        """
        logger.info(
            "PRESENCE received user message",
            extra={"session_id": self._session_id, "message": message[:100]},
        )
        
        # Send to Gemini
        await self.send_text(message)
        
        # Add to conversation
        await session_service.add_conversation_entry(
            self._session_id,
            role="user",
            content=message,
        )


# Global agent instance (will be instantiated per session)
presence_agent: Optional[PresenceAgent] = None
