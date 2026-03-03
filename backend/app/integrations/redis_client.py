"""
Redis client for real-time state management and Pub/Sub.

Provides:
- Session state caching
- Cross-soul coordination
- Real-time message broadcasting
"""

import json
import logging
from typing import Any, AsyncIterator, Dict, List, Optional

import redis.asyncio as redis
from redis.asyncio import Redis

from app.core.config import get_settings
from app.core.logging import get_logger
from app.models.session import SessionState, SoulType, SoulActivity

logger = get_logger(__name__)
settings = get_settings()


class RedisClient:
    """
    Async Redis client for LUMINA.
    
    Handles:
    - Session state storage with TTL
    - Real-time Pub/Sub for cross-soul coordination
    - Rate limiting
    - Presence detection
    """

    def __init__(self):
        self._client: Optional[Redis] = None
        self._pubsub: Optional[redis.client.PubSub] = None
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize Redis connection."""
        if self._initialized:
            return
        
        logger.info("Initializing Redis client")
        
        # Build connection URL
        redis_url = str(settings.redis_dsn)
        
        # Create client
        self._client = redis.from_url(
            redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=100,
        )
        
        # Test connection
        await self._client.ping()
        
        self._initialized = True
        logger.info("Redis client initialized")

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Redis client not initialized. Call initialize() first.")

    # Session State Management
    async def set_session_state(
        self,
        session_id: str,
        state: SessionState,
        ttl: int = 3600,
    ) -> None:
        """
        Store session state in Redis with TTL.
        
        Args:
            session_id: Session identifier
            state: SessionState object
            ttl: Time-to-live in seconds
        """
        self._ensure_initialized()
        
        key = f"session:{session_id}:state"
        data = state.model_dump_json()
        await self._client.setex(key, ttl, data)
        
        logger.debug("Session state stored", extra={"session_id": session_id})

    async def get_session_state(self, session_id: str) -> Optional[SessionState]:
        """
        Retrieve session state from Redis.
        
        Args:
            session_id: Session identifier
            
        Returns:
            SessionState or None if not found/expired
        """
        self._ensure_initialized()
        
        key = f"session:{session_id}:state"
        data = await self._client.get(key)
        
        if not data:
            return None
        
        return SessionState.model_validate_json(data)

    async def update_soul_activity(
        self,
        session_id: str,
        soul_type: SoulType,
        activity: SoulActivity,
    ) -> None:
        """
        Update soul activity in session state atomically.
        
        Args:
            session_id: Session identifier
            soul_type: Type of soul
            activity: SoulActivity object
        """
        self._ensure_initialized()
        
        # Use Lua script for atomic read-modify-write
        lua_script = """
        local key = KEYS[1]
        local soul_type = ARGV[1]
        local activity_json = ARGV[2]
        
        local current = redis.call('GET', key)
        if current then
            local state = cjson.decode(current)
            state.souls[soul_type] = cjson.decode(activity_json)
            state.updated_at = os.date('!%Y-%m-%dT%H:%M:%SZ')
            redis.call('SET', key, cjson.encode(state))
            return 1
        end
        return 0
        """
        
        key = f"session:{session_id}:state"
        activity_json = activity.model_dump_json()
        
        result = await self._client.eval(
            lua_script,
            1,
            key,
            soul_type.value,
            activity_json,
        )
        
        if result:
            logger.debug("Soul activity updated", extra={"session_id": session_id, "soul": soul_type})
        else:
            logger.warning("Session state not found during soul update", extra={"session_id": session_id})

    async def get_active_souls(self, session_id: str) -> List[SoulType]:
        """
        Get list of currently active souls for session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of active soul types
        """
        state = await self.get_session_state(session_id)
        if not state:
            return []
        
        return state.get_active_souls()

    # Pub/Sub for Cross-Soul Coordination
    async def publish(
        self,
        channel: str,
        message: Dict[str, Any],
    ) -> int:
        """
        Publish message to Redis channel.
        
        Args:
            channel: Channel name
            message: Message dict (will be JSON serialized)
            
        Returns:
            Number of subscribers that received the message
        """
        self._ensure_initialized()
        
        payload = json.dumps(message, default=str)
        result = await self._client.publish(channel, payload)
        
        logger.debug("Message published", extra={"channel": channel, "subscribers": result})
        return result

    async def subscribe(self, *channels: str) -> None:
        """
        Subscribe to channels for receiving messages.
        
        Args:
            *channels: Channel names to subscribe to
        """
        self._ensure_initialized()
        
        if not self._pubsub:
            self._pubsub = self._client.pubsub()
        
        await self._pubsub.subscribe(*channels)
        logger.info("Subscribed to channels", extra={"channels": channels})

    async def unsubscribe(self, *channels: str) -> None:
        """
        Unsubscribe from channels.
        
        Args:
            *channels: Channel names to unsubscribe from
        """
        if self._pubsub:
            await self._pubsub.unsubscribe(*channels)
            logger.info("Unsubscribed from channels", extra={"channels": channels})

    async def listen(self) -> AsyncIterator[Dict[str, Any]]:
        """
        Listen for messages on subscribed channels.
        
        Yields:
            Dict with 'channel', 'data', 'type' keys
        """
        if not self._pubsub:
            raise RuntimeError("Not subscribed to any channels. Call subscribe() first.")
        
        async for message in self._pubsub.listen():
            if message["type"] == "message":
                data = json.loads(message["data"])
                yield {
                    "channel": message["channel"],
                    "data": data,
                    "type": message["type"],
                }

    # Rate Limiting
    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        period: int = 60,
    ) -> bool:
        """
        Check if action is within rate limit.
        
        Args:
            key: Rate limit key (e.g., "session:{id}:requests")
            limit: Maximum requests allowed
            period: Time window in seconds
            
        Returns:
            True if within limit, False if exceeded
        """
        self._ensure_initialized()
        
        current = await self._client.incr(key)
        if current == 1:
            await self._client.expire(key, period)
        
        return current <= limit

    # Connection Health
    async def health_check(self) -> bool:
        """
        Check Redis connection health.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            self._ensure_initialized()
            await self._client.ping()
            return True
        except Exception as e:
            logger.error("Redis health check failed", extra={"error": str(e)})
            return False

    async def close(self) -> None:
        """Close Redis connections."""
        if self._pubsub:
            await self._pubsub.close()
            self._pubsub = None
        
        if self._client:
            await self._client.close()
            self._client = None
            self._initialized = False
            logger.info("Redis client closed")


# Global client instance
redis_client = RedisClient()
