"""
LUMINA Backend Main Application

FastAPI server with WebSocket endpoints for three souls.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Set

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import setup_logging, get_logger
from app.integrations.redis_client import redis_client
from app.integrations.firestore import firestore_client
from app.integrations.pubsub import pubsub_client
from app.integrations.cloud_storage import cloud_storage_client
from app.integrations.tts import tts_client
from app.integrations.imagen import imagen_client
from app.services.session_service import session_service
from app.souls.presence import presence_agent
from app.souls.chronicle import chronicle_agent
from app.souls.conductor import conductor_agent

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown of all services.
    """
    # Startup
    logger.info("Starting LUMINA backend...")
    
    try:
        # Initialize logging
        setup_logging(
            level=settings.log_level,
            environment=settings.app_env,
        )
        
        # Initialize all services
        await redis_client.initialize()
        await firestore_client.initialize()
        await pubsub_client.initialize()
        await cloud_storage_client.initialize()
        await tts_client.initialize()
        await imagen_client.initialize()
        await session_service.initialize()
        
        logger.info("All services initialized successfully")
        
        yield
        
    except Exception as e:
        logger.error("Failed to initialize services", extra={"error": str(e)})
        raise
    
    finally:
        # Shutdown
        logger.info("Shutting down LUMINA backend...")
        
        # Close all agents
        if presence_agent:
            await presence_agent.stop_processing()
        if chronicle_agent:
            await chronicle_agent.stop_processing()
        if conductor_agent:
            await conductor_agent.stop_processing()
        
        # Close services
        await session_service.close()
        await pubsub_client.close()
        await cloud_storage_client.close()
        await tts_client.close()
        await imagen_client.close()
        await redis_client.close()
        await firestore_client.close()
        
        logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="LUMINA Backend",
    description="Sovereign Multi-Soul AI Agent System",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "lumina-backend"}


# WebSocket endpoints
@app.websocket("/ws/presence/{session_id}")
async def websocket_presence(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for PRESENCE soul.
    
    Receives: camera frames, audio chunks, user text
    Sends: proactive speech, perception annotations
    """
    await websocket.accept()
    
    try:
        # Initialize PRESENCE agent for this session
        global presence_agent
        presence_agent = PresenceAgent()
        await presence_agent.initialize(session_id)
        await presence_agent.start_processing()
        
        logger.info("PRESENCE WebSocket connected", extra={"session_id": session_id})
        
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "soul": "presence",
            "session_id": session_id,
        })
        
        # Main message loop
        while True:
            # Receive message from frontend
            data = await websocket.receive_json()
            
            message_type = data.get("type")
            
            if message_type == "camera_frame":
                # Binary data expected in separate frame
                frame_bytes = await websocket.receive_bytes()
                await presence_agent.process_camera_frame(frame_bytes)
                
            elif message_type == "audio_chunk":
                # Binary audio data
                audio_bytes = await websocket.receive_bytes()
                await presence_agent.process_audio_chunk(audio_bytes)
                
            elif message_type == "text":
                # User text message
                text = data.get("text", "")
                await presence_agent.handle_user_message(text)
                
                # Echo back acknowledgment
                await websocket.send_json({
                    "type": "ack",
                    "message": "Text received",
                })
                
            elif message_type == "ping":
                # Keepalive ping
                await websocket.send_json({"type": "pong"})
                
            else:
                logger.warning(
                    "Unknown message type",
                    extra={"session_id": session_id, "type": message_type},
                )
                
    except WebSocketDisconnect:
        logger.info("PRESENCE WebSocket disconnected", extra={"session_id": session_id})
    except Exception as e:
        logger.error(
            "PRESENCE WebSocket error",
            extra={"session_id": session_id, "error": str(e)},
        )
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except:
            pass
    finally:
        # Cleanup
        if presence_agent:
            await presence_agent.stop_processing()


@app.websocket("/ws/chronicle/{session_id}")
async def websocket_chronicle(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for CHRONICLE soul.
    
    Receives: scene triggers
    Sends: generated content (text, image URLs, audio URLs)
    """
    await websocket.accept()
    
    try:
        global chronicle_agent
        chronicle_agent = ChronicleAgent()
        await chronicle_agent.initialize(session_id)
        await chronicle_agent.start_processing()
        
        logger.info("CHRONICLE WebSocket connected", extra={"session_id": session_id})
        
        await websocket.send_json({
            "type": "connected",
            "soul": "chronicle",
            "session_id": session_id,
        })
        
        # For now, just keep connection alive
        # In production, would send generated content as it's created
        while True:
            data = await websocket.receive_json()
            
            # Could receive manual triggers from frontend
            # For now, just acknowledge
            await websocket.send_json({
                "type": "ack",
                "message": "CHRONICLE listening",
            })
            
    except WebSocketDisconnect:
        logger.info("CHRONICLE WebSocket disconnected", extra={"session_id": session_id})
    except Exception as e:
        logger.error(
            "CHRONICLE WebSocket error",
            extra={"session_id": session_id, "error": str(e)},
        )
    finally:
        if chronicle_agent:
            await chronicle_agent.stop_processing()


@app.websocket("/ws/conductor/{session_id}")
async def websocket_conductor(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for CONDUCTOR soul.
    
    Receives: user voice commands
    Sends: action plans, execution status
    """
    await websocket.accept()
    
    try:
        global conductor_agent
        conductor_agent = ConductorAgent()
        await conductor_agent.initialize(session_id)
        await conductor_agent.start_processing()
        
        logger.info("CONDUCTOR WebSocket connected", extra={"session_id": session_id})
        
        await websocket.send_json({
            "type": "connected",
            "soul": "conductor",
            "session_id": session_id,
        })
        
        while True:
            data = await websocket.receive_json()
            
            message_type = data.get("type")
            
            if message_type == "command":
                command = data.get("command", "")
                plan = await conductor_agent.handle_user_command(command)
                
                # Send plan back to frontend
                await websocket.send_json({
                    "type": "action_plan",
                    "plan": plan.model_dump(),
                })
                
            elif message_type == "ping":
                await websocket.send_json({"type": "pong"})
                
            else:
                logger.warning(
                    "Unknown message type for CONDUCTOR",
                    extra={"type": message_type},
                )
                
    except WebSocketDisconnect:
        logger.info("CONDUCTOR WebSocket disconnected", extra={"session_id": session_id})
    except Exception as e:
        logger.error(
            "CONDUCTOR WebSocket error",
            extra={"session_id": session_id, "error": str(e)},
        )
    finally:
        if conductor_agent:
            await conductor_agent.stop_processing()


# Session management endpoints
@app.post("/api/sessions")
async def create_session(user_id: Optional[str] = None):
    """
    Create a new LUMINA session.
    
    Returns:
        Session ID and initial state
    """
    try:
        session = await session_service.create_session(user_id=user_id)
        
        return {
            "session_id": session.session_id,
            "created_at": session.created_at.isoformat(),
            "souls": list(session.souls.keys()),
        }
    except Exception as e:
        logger.error("Failed to create session", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to create session")


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """
    Get session state.
    
    Returns:
        Session state including soul activities
    """
    try:
        session = await session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return session.model_dump()
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get session", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to get session")


@app.post("/api/sessions/{session_id}/end")
async def end_session(session_id: str):
    """
    End a session gracefully.
    
    Returns:
        Confirmation
    """
    try:
        session = await session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.is_active = False
        await session_service.update_session(session)
        
        return {"status": "ended", "session_id": session_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to end session", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to end session")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.app_debug,
        log_level=settings.log_level.lower(),
    )
