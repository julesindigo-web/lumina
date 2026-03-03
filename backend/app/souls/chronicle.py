"""
CHRONICLE Soul — Multimedia generation engine.

Creates text + images + audio + video from camera feed and context.
"""

import asyncio
import json
import logging
import uuid
from typing import Any, Dict, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.integrations.gemini import GeminiStandardClient
from app.integrations.imagen import imagen_client
from app.integrations.pubsub import pubsub_client
from app.integrations.redis_client import redis_client
from app.integrations.tts import tts_client
from app.integrations.cloud_storage import cloud_storage_client
from app.models.messages import ChronicleOutput
from app.models.session import SoulActivity, SoulState, SoulType
from app.services.session_service import session_service

logger = get_logger(__name__)
settings = get_settings()


class ChronicleAgent:
    """
    CHRONICLE soul agent.
    
    Responsibilities:
    - Generate multimedia content from camera feed + context
    - Create recipe cards, fitness journals, presentation summaries
    - Coordinate with PRESENCE for context and CONDUCTOR for actions
    - Store generated assets in Cloud Storage
    - Publish outputs to stream
    """

    def __init__(self):
        self._gemini: Optional[GeminiStandardClient] = None
        self._session_id: Optional[str] = None
        self._running = False
        self._tasks: list[asyncio.Task] = []

    async def initialize(
        self,
        session_id: str,
    ) -> None:
        """
        Initialize CHRONICLE agent.
        
        Args:
            session_id: Session identifier
        """
        self._session_id = session_id
        
        # Initialize Gemini Pro client
        self._gemini = GeminiStandardClient(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_chronicle,
        )
        await self._gemini.initialize()
        
        # Initialize other services
        await cloud_storage_client.initialize()
        
        # Update session state
        await session_service.connect_soul(session_id, SoulType.CHRONICLE)
        await session_service.update_soul_activity(
            session_id,
            SoulType.CHRONICLE,
            SoulState.IDLE,
            activity_level=0.1,
            current_task="Ready to create",
        )
        
        logger.info("CHRONICLE agent initialized", extra={"session_id": session_id})

    async def process_scene(
        self,
        scene_description: str,
        camera_frame_url: Optional[str] = None,
        user_speech: Optional[str] = None,
        presence_context: Optional[Dict[str, Any]] = None,
    ) -> ChronicleOutput:
        """
        Process a scene and generate multimedia content.
        
        Args:
            scene_description: Description of what's happening
            camera_frame_url: URL to current camera frame (optional)
            user_speech: Recent user speech transcript (optional)
            presence_context: Context from PRESENCE (objects detected, etc.)
            
        Returns:
            ChronicleOutput with generated content
        """
        if not self._gemini:
            raise RuntimeError("CHRONICLE not initialized")
        
        await session_service.update_soul_activity(
            self._session_id,
            SoulType.CHRONICLE,
            SoulState.GENERATING,
            activity_level=0.9,
            current_task="Creating content...",
        )
        
        try:
            # Build prompt for multimedia generation
            prompt = self._build_chronicle_prompt(
                scene_description=scene_description,
                user_speech=user_speech,
                presence_context=presence_context,
            )
            
            # Call Gemini Pro
            response = await self._gemini.generate(
                prompt=prompt,
                temperature=0.8,
                max_output_tokens=4096,
            )
            
            # Parse response (expecting JSON structure)
            content = self._parse_chronicle_response(response)
            
            # Generate image if needed
            if content.get("image_prompt"):
                image_bytes = await imagen_client.generate(
                    prompt=content["image_prompt"],
                    aspect_ratio="4:3",  # Recipe card format
                )
                
                # Upload to Cloud Storage
                image_url = await cloud_storage_client.upload_image(
                    session_id=self._session_id,
                    image_data=image_bytes[0],
                    content_type="image/png",
                    metadata={"type": "chronicle_image", "prompt": content["image_prompt"]},
                )
                content["image_url"] = image_url
            
            # Generate audio narration if needed
            if content.get("audio_script"):
                audio_bytes = await tts_client.synthesize(
                    content["audio_script"],
                    emotion="warm",
                )
                
                audio_url = await cloud_storage_client.upload_audio(
                    session_id=self._session_id,
                    audio_data=audio_bytes,
                    content_type="audio/mpeg",
                    metadata={"type": "chronicle_audio", "script": content["audio_script"][:100]},
                )
                content["audio_url"] = audio_url
            
            # Create output message
            output = ChronicleOutput(
                message_id=str(uuid.uuid4()),
                session_id=self._session_id,
                source_soul="chronicle",
                output_type="multimedia",
                text_content=content.get("text_content"),
                image_prompt=content.get("image_prompt"),
                image_url=content.get("image_url"),
                audio_script=content.get("audio_script"),
                audio_url=content.get("audio_url"),
                video_plan=content.get("video_plan"),
                metadata={"scene_description": scene_description},
            )
            
            # Publish to Pub/Sub
            await pubsub_client.publish(
                "chronicle-output",
                output,
            )
            
            # Add to conversation
            await session_service.add_conversation_entry(
                self._session_id,
                role="chronicle",
                content=json.dumps(content),
                metadata={"output_type": "multimedia"},
            )
            
            # Store asset references
            if content.get("image_url"):
                await session_service.add_asset_reference(
                    self._session_id,
                    "image",
                    content["image_url"],
                )
            if content.get("audio_url"):
                await session_service.add_asset_reference(
                    self._session_id,
                    "audio",
                    content["audio_url"],
                )
            
            logger.info(
                "CHRONICLE output generated",
                extra={"session_id": self._session_id, "output_type": output.output_type},
            )
            
            return output
            
        finally:
            # Return to idle
            await session_service.update_soul_activity(
                self._session_id,
                SoulType.CHRONICLE,
                SoulState.IDLE,
                activity_level=0.1,
                current_task="Waiting...",
            )

    def _build_chronicle_prompt(
        self,
        scene_description: str,
        user_speech: Optional[str],
        presence_context: Optional[Dict[str, Any]],
    ) -> str:
        """
        Build prompt for CHRONICLE generation.
        
        Args:
            scene_description: What's happening
            user_speech: User's recent speech
            presence_context: Context from PRESENCE
            
        Returns:
            Structured prompt for Gemini
        """
        prompt = f"""You are LUMINA CHRONICLE — the creative soul that transforms moments into beautiful multimedia memories.

Current scene: {scene_description}

User said: {user_speech or "(silent)"}

Objects detected: {presence_context.get("objects_detected", []) if presence_context else "None"}

Your task: Create a beautiful, useful artifact from this moment. Be creative. Be practical. Be stunning.

Respond with JSON (no markdown):
{{
  "text_content": "Beautiful formatted text (recipe, journal entry, summary)",
  "image_prompt": "Detailed image generation prompt for Imagen 3",
  "audio_script": "Narration script for TTS (warm, encouraging tone)",
  "video_plan": "Optional: brief description of highlight reel"
}}

Guidelines:
- Text: Clear, elegant, useful. Include emojis sparingly.
- Image: Photorealistic or artistic depending on context. Cooking? Warm kitchen lighting. Work? Clean professional.
- Audio: 30-60 seconds narration, warm and encouraging
- Be concise but complete

Example for cooking:
{{
  "text_content": "🍝 **Carbonara Perfect**\\n\\nIngredients: eggs, pancetta, pecorino, pepper\\n\\nKey moment: Remove from heat before adding eggs to prevent scrambling.\\n\\nChef's tip: Reserve pasta water for silky sauce.",
  "image_prompt": "Professional food photography, carbonara in ceramic bowl, golden eggs glistening, rustic wooden table, warm kitchen lighting, shallow depth of field",
  "audio_script": "You're doing great. Remember, take the pan off the heat before adding the eggs. That's the secret to perfect carbonara...",
  "video_plan": "Quick cuts: mixing eggs, adding pasta, final garnish. 5 second highlight."
}}

Now create your masterpiece."""
        
        return prompt

    def _parse_chronicle_response(self, response: str) -> Dict[str, Any]:
        """
        Parse Gemini response into structured content.
        
        Args:
            response: Raw text from Gemini
            
        Returns:
            Dict with text_content, image_prompt, audio_script, video_plan
        """
        try:
            # Try to extract JSON from response
            # Gemini might wrap JSON in markdown code blocks
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            
            if json_start != -1 and json_end != -1:
                json_str = response[json_start:json_end]
                content = json.loads(json_str)
            else:
                # Fallback: treat entire response as text content
                content = {"text_content": response}
            
            # Validate required fields
            if "text_content" not in content:
                content["text_content"] = "Content generated"
            
            return content
            
        except json.JSONDecodeError as e:
            logger.error(
                "Failed to parse CHRONICLE response",
                extra={"error": str(e), "response": response[:200]},
            )
            # Return as plain text
            return {"text_content": response}

    async def start_processing(self) -> None:
        """Start listening for scene events."""
        if not self._session_id:
            raise RuntimeError("CHRONICLE not initialized")
        
        self._running = True
        
        # Subscribe to presence events
        await pubsub_client.subscribe(
            "presence-events",
            self._handle_presence_event,
        )
        
        # Start heartbeat task
        heartbeat_task = asyncio.create_task(self._heartbeat())
        self._tasks.append(heartbeat_task)
        
        logger.info("CHRONICLE processing started", extra={"session_id": self._session_id})

    async def stop_processing(self) -> None:
        """Stop processing."""
        self._running = False
        
        for task in self._tasks:
            task.cancel()
        
        await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()
        
        if self._gemini:
            await self._gemini.close()
            self._gemini = None
        
        if self._session_id:
            await session_service.disconnect_soul(self._session_id, SoulType.CHRONICLE)
        
        logger.info("CHRONICLE processing stopped", extra={"session_id": self._session_id})

    async def _handle_presence_event(self, event: Any) -> None:
        """
        Handle event from PRESENCE.
        
        Args:
            event: PresenceEvent or other message
        """
        # Only process if this is a perception or speech event
        if not hasattr(event, 'event_type'):
            return
        
        if event.event_type not in ["perception", "speech"]:
            return
        
        # Extract scene description
        scene_desc = event.scene_description or event.transcript or "Activity detected"
        
        # Process scene asynchronously (don't block)
        asyncio.create_task(
            self.process_scene(
                scene_description=scene_desc,
                user_speech=event.transcript,
                presence_context={
                    "objects_detected": [obj.model_dump() for obj in event.objects_detected],
                    "confidence": event.confidence,
                } if event.objects_detected else {},
            )
        )

    async def _heartbeat(self) -> None:
        """Send periodic heartbeat to maintain connection."""
        while self._running:
            await asyncio.sleep(30)
            
            if self._session_id:
                await session_service.update_soul_activity(
                    self._session_id,
                    SoulType.CHRONICLE,
                    SoulState.IDLE,
                    activity_level=0.1,
                )


# Global agent instance (per session)
chronicle_agent: Optional[ChronicleAgent] = None
