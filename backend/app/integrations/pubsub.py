"""
Cloud Pub/Sub client for inter-soul messaging.

Provides asynchronous publish/subscribe for coordination between souls.
"""

import asyncio
import json
import logging
from typing import Any, Callable, Dict, List, Optional

from google.cloud import pubsub_v1
from google.cloud.pubsub_v1.subscriber.message import Message
from google.pubsub_v1 import publisher as pubsub_publisher
from google.api_core import retry as retries

from app.core.config import get_settings
from app.core.logging import get_logger
from app.models.messages import MessageBase

logger = get_logger(__name__)
settings = get_settings()


class PubSubClient:
    """
    Pub/Sub client for LUMINA inter-soul communication.
    
    Provides:
    - Topic publishing
    - Subscription pulling with async callbacks
    - Automatic retry with exponential backoff
    - Message ordering (if needed)
    """

    def __init__(self):
        self._publisher: Optional[pubsub_publisher.Client] = None
        self._subscriber: Optional[pubsub_v1.SubscriberClient] = None
        self._topic_paths: Dict[str, str] = {}
        self._subscription_paths: Dict[str, str] = {}
        self._initialized = False
        self._subscription_handlers: Dict[str, Callable] = {}

    async def initialize(self) -> None:
        """Initialize Pub/Sub clients."""
        if self._initialized:
            return
        
        logger.info("Initializing Pub/Sub client")
        
        # Both publisher and subscriber use same client
        self._publisher = pubsub_publisher.Client()
        self._subscriber = pubsub_v1.SubscriberClient()
        
        # Build topic paths
        project_path = f"projects/{settings.google_cloud_project}"
        self._topic_paths["presence"] = self._publisher.topic_path(
            settings.google_cloud_project, settings.pubsub_topic_presence
        )
        self._topic_paths["chronicle"] = self._publisher.topic_path(
            settings.google_cloud_project, settings.pubsub_topic_chronicle
        )
        self._topic_paths["conductor"] = self._publisher.topic_path(
            settings.google_cloud_project, settings.pubsub_topic_conductor
        )
        
        # Ensure topics exist (create if needed)
        await self._ensure_topics_exist()
        
        self._initialized = True
        logger.info("Pub/Sub client initialized")

    async def _ensure_topics_exist(self) -> None:
        """Create topics if they don't exist."""
        for name, topic_path in self._topic_paths.items():
            try:
                # Check if topic exists
                self._publisher.get_topic(request={"topic": topic_path})
                logger.debug(f"Topic exists: {name}")
            except Exception:
                # Topic doesn't exist, create it
                logger.info(f"Creating topic: {name}")
                self._publisher.create_topic(request={"name": topic_path})

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Pub/Sub client not initialized. Call initialize() first.")

    # Publishing
    async def publish(
        self,
        topic: str,
        message: MessageBase,
        ordering_key: Optional[str] = None,
    ) -> str:
        """
        Publish message to a topic.
        
        Args:
            topic: Topic name ('presence', 'chronicle', 'conductor')
            message: MessageBase-derived object
            ordering_key: Optional ordering key for ordered delivery
            
        Returns:
            Published message ID
        """
        self._ensure_initialized()
        
        if topic not in self._topic_paths:
            raise ValueError(f"Unknown topic: {topic}")
        
        # Serialize message
        data = message.model_dump_json().encode("utf-8")
        
        # Create future
        future = self._publisher.publish(
            self._topic_paths[topic],
            data=data,
            ordering_key=ordering_key or message.session_id,
        )
        
        # Wait for publish confirmation (with timeout)
        try:
            message_id = await asyncio.wait_for(future, timeout=10.0)
            logger.debug(
                "Message published",
                extra={"topic": topic, "message_id": message_id, "session_id": message.session_id},
            )
            return message_id
        except asyncio.TimeoutError:
            logger.error("Publish timeout", extra={"topic": topic})
            future.cancel()
            raise

    # Subscribing
    async def subscribe(
        self,
        topic: str,
        callback: Callable[[MessageBase], None],
        subscription_name: Optional[str] = None,
    ) -> str:
        """
        Subscribe to a topic with callback.
        
        Args:
            topic: Topic name ('presence', 'chronicle', 'conductor')
            callback: Async function to call for each message
            subscription_name: Custom subscription name (default: auto-generated)
            
        Returns:
            Subscription name
        """
        self._ensure_initialized()
        
        if topic not in self._topic_paths:
            raise ValueError(f"Unknown topic: {topic}")
        
        # Build subscription name
        if not subscription_name:
            subscription_name = f"lumina-{topic}-sub-{settings.google_cloud_project}"
        
        subscription_path = self._subscriber.subscription_path(
            settings.google_cloud_project, subscription_name
        )
        
        # Create subscription if needed
        try:
            self._subscriber.get_subscription(request={"subscription": subscription_path})
            logger.debug(f"Subscription exists: {subscription_name}")
        except Exception:
            logger.info(f"Creating subscription: {subscription_name}")
            self._subscriber.create_subscription(
                request={
                    "name": subscription_path,
                    "topic": self._topic_paths[topic],
                    "ack_deadline_seconds": 30,
                    "message_retention_duration": {"seconds": 604800},  # 7 days
                }
            )
        
        # Define callback wrapper
        def callback_wrapper(message: Message) -> None:
            try:
                # Parse message data
                data = json.loads(message.data.decode("utf-8"))
                
                # Determine message type and create appropriate model
                # This is simplified - in reality we'd inspect the message
                msg = MessageBase(**data)
                
                # Call user callback
                asyncio.create_task(callback(msg))
                
                # Acknowledge
                message.ack()
            except Exception as e:
                logger.error("Error processing message", extra={"error": str(e)})
                message.nack()
        
        # Start subscriber
        streaming_pull_future = self._subscriber.subscribe(
            subscription_path, callback=callback_wrapper
        )
        
        self._subscription_handlers[subscription_name] = streaming_pull_future
        
        logger.info(
            "Subscribed to topic",
            extra={"topic": topic, "subscription": subscription_name},
        )
        
        return subscription_name

    async def unsubscribe(self, subscription_name: str) -> None:
        """
        Unsubscribe from a subscription.
        
        Args:
            subscription_name: Subscription to unsubscribe
        """
        if subscription_name in self._subscription_handlers:
            future = self._subscription_handlers[subscription_name]
            future.cancel()
            del self._subscription_handlers[subscription_name]
            logger.info("Unsubscribed", extra={"subscription": subscription_name})

    async def close(self) -> None:
        """Close Pub/Sub clients."""
        # Cancel all subscriptions
        for future in self._subscription_handlers.values():
            future.cancel()
        self._subscription_handlers.clear()
        
        if self._publisher:
            self._publisher.stop()
            self._publisher = None
        
        if self._subscriber:
            self._subscriber.close()
            self._subscriber = None
        
        self._initialized = False
        logger.info("Pub/Sub client closed")


# Global client instance
pubsub_client = PubSubClient()
