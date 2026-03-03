"""
Gemini API clients for the three souls.

Provides wrappers around Gemini 2.5 Flash Live, Gemini 2.5 Pro, and Gemini 2.5 Flash multimodal.
"""

import asyncio
import json
import logging
from typing import Any, AsyncIterator, Dict, List, Optional

import google.auth
from google.auth.transport.requests import Request
from google.cloud import aiplatform
from google.cloud.aiplatform.gapic.schema import predict
from google.oauth2 import service_account
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class GeminiLiveSession:
    """
    WebSocket-like session for Gemini 2.5 Flash Live API.
    
    Provides real-time bidirectional audio/video/text streaming.
    """

    def __init__(
        self,
        project_id: str,
        location: str,
        model_name: str,
        api_key: str,
    ):
        self.project_id = project_id
        self.location = location
        self.model_name = model_name
        self.api_key = api_key
        self._session = None
        self._connected = False

    async def connect(self, system_prompt: str) -> None:
        """Establish connection to Gemini Live API."""
        logger.info("Connecting to Gemini Live", extra={"model": self.model_name})
        
        # Initialize Vertex AI
        aiplatform.init(
            project=self.project_id,
            location=self.location,
            credentials=service_account.Credentials.from_service_account_file(
                settings.google_application_credentials
            ) if settings.google_application_credentials else None,
        )
        
        # Create endpoint
        endpoint = aiplatform.Endpoint(
            f"projects/{self.project_id}/locations/{self.location}/publishers/google/models/{self.model_name}"
        )
        
        # For Live API, we'll use streaming predict
        # Note: Actual Live API implementation may differ based on SDK support
        self._session = endpoint
        self._connected = True
        logger.info("Connected to Gemini Live")

    async def send_audio(self, audio_data: bytes) -> None:
        """Send audio chunk to Gemini."""
        if not self._connected:
            raise RuntimeError("Not connected to Gemini Live")
        
        # Convert audio to appropriate format
        # Implementation depends on Gemini Live API specifics
        logger.debug("Sending audio chunk", extra={"size": len(audio_data)})

    async def send_video_frame(self, frame_data: bytes) -> None:
        """Send video frame to Gemini."""
        if not self._connected:
            raise RuntimeError("Not connected to Gemini Live")
        
        logger.debug("Sending video frame", extra={"size": len(frame_data)})

    async def send_text(self, text: str) -> None:
        """Send text message to Gemini."""
        if not self._connected:
            raise RuntimeError("Not connected to Gemini Live")
        
        logger.debug("Sending text", extra={"text": text[:100]})

    async def receive(self) -> AsyncIterator[Dict[str, Any]]:
        """Receive responses from Gemini."""
        if not self._connected:
            raise RuntimeError("Not connected to Gemini Live")
        
        # This is a placeholder - actual implementation depends on Gemini Live API
        # Should yield dicts with keys: text, audio, video, metadata
        yield {"text": "Placeholder response", "done": True}

    async def close(self) -> None:
        """Close the connection."""
        if self._session:
            self._connected = False
            logger.info("Disconnected from Gemini Live")


class GeminiStandardClient:
    """
    Standard (non-live) Gemini API client for CHRONICLE and CONDUCTOR.
    """

    def __init__(self, project_id: str, location: str, model_name: str):
        self.project_id = project_id
        self.location = location
        self.model_name = model_name
        self._endpoint = None

    async def initialize(self) -> None:
        """Initialize the client."""
        logger.info("Initializing Gemini client", extra={"model": self.model_name})
        
        aiplatform.init(
            project=self.project_id,
            location=self.location,
            credentials=service_account.Credentials.from_service_account_file(
                settings.google_application_credentials
            ) if settings.google_application_credentials else None,
        )
        
        self._endpoint = aiplatform.Endpoint(
            f"projects/{self.project_id}/locations/{self.location}/publishers/google/models/{self.model_name}"
        )
        logger.info("Gemini client initialized")

    async def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: int = 2048,
        **kwargs: Any,
    ) -> str:
        """
        Generate text from Gemini.
        
        Args:
            prompt: User prompt
            context: Additional context
            temperature: Sampling temperature (0-1)
            max_output_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        if not self._endpoint:
            await self.initialize()
        
        # Build instances
        instances = [{"prompt": prompt, "context": context or ""}]
        
        # Predict
        response = self._endpoint.predict(
            instances=instances,
            parameters={
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens,
                **kwargs,
            },
        )
        
        # Extract text
        predictions = response.predictions
        if not predictions:
            raise ValueError("Empty response from Gemini")
        
        return predictions[0]

    async def generate_multimodal(
        self,
        contents: List[Dict[str, Any]],
        temperature: float = 0.7,
        max_output_tokens: int = 4096,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """
        Generate multimodal content (text + image).
        
        Args:
            contents: List of content parts (text, image, etc.)
            temperature: Sampling temperature
            max_output_tokens: Maximum tokens
            
        Returns:
            Dictionary with generated content
        """
        if not self._endpoint:
            await self.initialize()
        
        # Build instances
        instances = [{"contents": contents}]
        
        response = self._endpoint.predict(
            instances=instances,
            parameters={
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens,
                **kwargs,
            },
        )
        
        return response.predictions[0]

    async def close(self) -> None:
        """Clean up resources."""
        if self._endpoint:
            self._endpoint = None
            logger.info("Gemini client closed")


class GeminiClientFactory:
    """Factory for creating Gemini clients for each soul."""

    @staticmethod
    def create_presence_client() -> GeminiLiveSession:
        """Create client for PRESENCE soul (Live API)."""
        return GeminiLiveSession(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_presence,
            api_key=settings.gemini_api_key,
        )

    @staticmethod
    def create_chronicle_client() -> GeminiStandardClient:
        """Create client for CHRONICLE soul (Pro model)."""
        return GeminiStandardClient(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_chronicle,
        )

    @staticmethod
    def create_conductor_client() -> GeminiStandardClient:
        """Create client for CONDUCTOR soul (Flash multimodal)."""
        return GeminiStandardClient(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_conductor,
        )
