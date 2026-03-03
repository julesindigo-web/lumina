"""
Imagen 3 integration for CHRONICLE image generation.

Provides high-quality AI image generation for multimedia content.
"""

import logging
from typing import Optional

from google.cloud import aiplatform
from google.cloud.aiplatform.gapic.schema import predict

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class ImagenClient:
    """
    Imagen 3 client for image generation.
    
    Features:
    - Photorealistic image generation
    - Artistic style control
    - Negative prompts
    - Multiple aspect ratios
    """

    def __init__(self):
        self.project_id = settings.google_cloud_project
        self.location = settings.google_cloud_region
        self.model_name = "imagen-3.0-generate-001"  # Imagen 3
        self._endpoint = None
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize Imagen client."""
        if self._initialized:
            return
        
        logger.info("Initializing Imagen client")
        
        aiplatform.init(
            project=self.project_id,
            location=self.location,
        )
        
        self._endpoint = aiplatform.Endpoint(
            f"projects/{self.project_id}/locations/{self.location}/publishers/google/models/{self.model_id}"
        )
        
        self._initialized = True
        logger.info("Imagen client initialized")

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Imagen client not initialized. Call initialize() first.")

    async def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        aspect_ratio: str = "1:1",  # "1:1", "16:9", "9:16", "4:3"
        number_of_images: int = 1,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None,
    ) -> list[bytes]:
        """
        Generate images from text prompt.
        
        Args:
            prompt: Text description of desired image
            negative_prompt: What to avoid in image
            aspect_ratio: Output aspect ratio
            number_of_images: How many images to generate
            guidance_scale: How closely to follow prompt (1-20)
            seed: Random seed for reproducibility
            
        Returns:
            List of image bytes (PNG format)
        """
        self._ensure_initialized()
        
        # Build instance
        instance = {
            "prompt": prompt,
            "negative_prompt": negative_prompt or "",
            "aspect_ratio": aspect_ratio,
            "number_of_images": number_of_images,
            "guidance_scale": guidance_scale,
        }
        
        if seed is not None:
            instance["seed"] = seed
        
        instances = [instance]
        
        # Generate
        response = self._endpoint.predict(
            instances=instances,
            parameters={
                "temperature": 0.8,
            },
        )
        
        # Extract images
        predictions = response.predictions
        if not predictions:
            raise RuntimeError("No images generated")
        
        images = []
        for pred in predictions:
            # Each prediction contains base64-encoded images
            # Actual format depends on Imagen API response structure
            image_bytes = pred.get("bytes") or pred.get("image") or pred.get("b64_json")
            if image_bytes:
                images.append(image_bytes)
        
        logger.info(
            "Images generated",
            extra={"count": len(images), "aspect_ratio": aspect_ratio},
        )
        
        return images

    async def close(self) -> None:
        """Clean up resources."""
        if self._endpoint:
            self._endpoint = None
            self._initialized = False
            logger.info("Imagen client closed")


# Global client instance
imagen_client = ImagenClient()
