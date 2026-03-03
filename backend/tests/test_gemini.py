"""
Tests for Gemini API clients.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.integrations.gemini import GeminiStandardClient, GeminiLiveSession


class TestGeminiStandardClient:
    """Tests for GeminiStandardClient."""

    @pytest.mark.asyncio
    async def test_initialize(self):
        """Test client initialization."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            mock_endpoint = MagicMock()
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            client = GeminiStandardClient(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-pro",
            )
            
            await client.initialize()
            
            mock_aiplatform.init.assert_called_once()
            mock_aiplatform.Endpoint.assert_called_once()
            assert client._endpoint == mock_endpoint

    @pytest.mark.asyncio
    async def test_generate(self):
        """Test text generation."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            # Mock endpoint and response
            mock_endpoint = MagicMock()
            mock_response = MagicMock()
            mock_response.predictions = [{"content": "Hello, world!"}]
            mock_endpoint.predict.return_value = mock_response
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            client = GeminiStandardClient(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-pro",
            )
            await client.initialize()
            
            result = await client.generate("Say hello")
            
            assert result == "Hello, world!"
            mock_endpoint.predict.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_multimodal(self):
        """Test multimodal generation."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            mock_endpoint = MagicMock()
            mock_response = MagicMock()
            mock_response.predictions = [{"text": "Image description"}]
            mock_endpoint.predict.return_value = mock_response
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            client = GeminiStandardClient(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-pro",
            )
            await client.initialize()
            
            contents = [{"text": "Describe this image"}]
            result = await client.generate_multimodal(contents)
            
            assert "text" in result or "content" in result


class TestGeminiLiveSession:
    """Tests for GeminiLiveSession."""

    @pytest.mark.asyncio
    async def test_connect(self):
        """Test Live API connection."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            mock_endpoint = MagicMock()
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            session = GeminiLiveSession(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-flash-live",
                api_key="test-key",
            )
            
            await session.connect("System prompt")
            
            assert session._connected is True
            assert session._session == mock_endpoint

    @pytest.mark.asyncio
    async def test_send_audio(self):
        """Test sending audio."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            mock_endpoint = MagicMock()
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            session = GeminiLiveSession(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-flash-live",
                api_key="test-key",
            )
            await session.connect("System prompt")
            
            await session.send_audio(b"fake audio data")
            
            # Should not raise

    @pytest.mark.asyncio
    async def test_close(self):
        """Test closing connection."""
        with patch("app.integrations.gemini.aiplatform") as mock_aiplatform:
            mock_endpoint = MagicMock()
            mock_aiplatform.Endpoint.return_value = mock_endpoint
            
            session = GeminiLiveSession(
                project_id="test-project",
                location="us-central1",
                model_name="gemini-2.5-flash-live",
                api_key="test-key",
            )
            await session.connect("System prompt")
            
            await session.close()
            
            assert session._connected is False
