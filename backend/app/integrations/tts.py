"""
Text-to-Speech integration using ElevenLabs and Google Cloud TTS.

Provides emotional, natural-sounding voice for LUMINA.
"""

import logging
from typing import Any, Dict, Optional

import aiohttp
from google.cloud import texttospeech

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class ElevenLabsTTS:
    """
    ElevenLabs Turbo v2.5 TTS client.
    
    Provides high-quality, emotional voice synthesis.
    """

    def __init__(self):
        self.api_key = settings.elevenlabs_api_key
        self.voice_id = settings.elevenlabs_voice_id
        self.base_url = "https://api.elevenlabs.io/v1"
        self._session: Optional[aiohttp.ClientSession] = None

    async def initialize(self) -> None:
        """Initialize HTTP session."""
        self._session = aiohttp.ClientSession(
            headers={"xi-api-key": self.api_key} if self.api_key else {}
        )

    async def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        stability: float = 0.5,
        similarity_boost: float = 0.8,
        style: float = 0.0,
        use_speaker_boost: bool = True,
    ) -> bytes:
        """
        Synthesize speech from text.
        
        Args:
            text: Text to synthesize
            voice_id: Voice ID (uses default if None)
            stability: Voice stability (0-1)
            similarity_boost: How much to stick to voice characteristics (0-1)
            style: Style exaggeration (0-1)
            use_speaker_boost: Enhance speaker similarity
            
        Returns:
            Raw audio bytes (MP3)
        """
        if not self._session:
            await self.initialize()
        
        voice = voice_id or self.voice_id
        if not voice:
            raise ValueError("No voice ID configured")
        
        url = f"{self.base_url}/text-to-speech/{voice}"
        
        payload = {
            "text": text,
            "model_id": "eleven-turbo-v2.5",
            "voice_settings": {
                "stability": stability,
                "similarity_boost": similarity_boost,
                "style": style,
                "use_speaker_boost": use_speaker_boost,
            },
        }
        
        async with self._session.post(url, json=payload) as response:
            if response.status != 200:
                error_text = await response.text()
                raise RuntimeError(f"ElevenLabs API error: {response.status} - {error_text}")
            
            audio_data = await response.read()
            logger.info("TTS synthesized", extra={"text_len": len(text), "audio_len": len(audio_data)})
            return audio_data

    async def close(self) -> None:
        """Close HTTP session."""
        if self._session:
            await self._session.close()
            self._session = None


class GoogleCloudTTS:
    """
    Google Cloud Text-to-Speech fallback.
    
    Uses WaveNet voices for natural sound.
    """

    def __init__(self):
        from google.cloud import texttospeech
        
        self.client = texttospeech.TextToSpeechClient()
        self.voice_name = "en-US-Neural2-A"  # Premium voice
        self.language_code = "en-US"

    async def synthesize(
        self,
        text: str,
        voice_name: Optional[str] = None,
        speaking_rate: float = 1.0,
        pitch: float = 0.0,
    ) -> bytes:
        """
        Synthesize speech using Google Cloud TTS.
        
        Args:
            text: Text to synthesize
            voice_name: Voice name (uses default if None)
            speaking_rate: Speed (0.25-4.0)
            pitch: Voice pitch (-20.0 to 20.0)
            
        Returns:
            Raw audio bytes (MP3)
        """
        voice = voice_name or self.voice_name
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        voice_params = texttospeech.VoiceSelectionParams(
            language_code=self.language_code,
            name=voice,
        )
        
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speaking_rate,
            pitch=pitch,
        )
        
        response = self.client.synthesize_speech(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config,
        )
        
        logger.info("Google TTS synthesized", extra={"text_len": len(text)})
        return response.audio_content

    def close(self) -> None:
        """Close client (Google client doesn't need explicit close)."""
        pass


class TTSClient:
    """
    Unified TTS client with fallback support.
    
    Primary: ElevenLabs (premium quality)
    Fallback: Google Cloud TTS (reliable)
    """

    def __init__(self):
        self.primary = ElevenLabsTTS()
        self.fallback = GoogleCloudTTS()
        self._use_fallback = False

    async def initialize(self) -> None:
        """Initialize TTS clients."""
        try:
            await self.primary.initialize()
            # Test connection
            test_audio = await self.primary.synthesize("Test")
            if len(test_audio) == 0:
                raise RuntimeError("ElevenLabs returned empty audio")
            logger.info("ElevenLabs TTS initialized successfully")
        except Exception as e:
            logger.warning(
                "ElevenLabs initialization failed, using Google TTS",
                extra={"error": str(e)},
            )
            self._use_fallback = True

    async def synthesize(
        self,
        text: str,
        emotion: Optional[str] = None,
        **kwargs: Any,
    ) -> bytes:
        """
        Synthesize speech with automatic fallback.
        
        Args:
            text: Text to synthesize
            emotion: Optional emotion for voice modulation
            **kwargs: Additional TTS parameters
            
        Returns:
            Audio bytes (MP3)
        """
        if self._use_fallback:
            return await self.fallback.synthesize(text, **kwargs)
        
        try:
            # Adjust voice settings based on emotion
            stability = kwargs.get("stability", 0.5)
            similarity_boost = kwargs.get("similarity_boost", 0.8)
            
            if emotion:
                # Map emotion to voice parameters
                emotion_map = {
                    "excited": {"stability": 0.3, "style": 0.4},
                    "calm": {"stability": 0.7, "style": -0.2},
                    "serious": {"stability": 0.8, "style": -0.4},
                    "playful": {"stability": 0.4, "style": 0.5},
                }
                if emotion in emotion_map:
                    stability = emotion_map[emotion]["stability"]
                    kwargs["style"] = emotion_map[emotion]["style"]
            
            return await self.primary.synthesize(
                text,
                stability=stability,
                similarity_boost=similarity_boost,
                **kwargs,
            )
        except Exception as e:
            logger.error(
                "Primary TTS failed, falling back",
                extra={"error": str(e)},
            )
            self._use_fallback = True
            return await self.fallback.synthesize(text, **kwargs)

    async def close(self) -> None:
        """Close all clients."""
        await self.primary.close()
        self.fallback.close()


# Global client instance
tts_client = TTSClient()
