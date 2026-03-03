#!/usr/bin/env python3
"""
Mock WebSocket Server for LUMINA Frontend Integration Testing

This server simulates the three soul agents (PRESENCE, CHRONICLE, CONDUCTOR)
by sending realistic mock data over WebSocket connections. Used for frontend
development and integration testing before connecting to real Gemini APIs.

Run with: python -m backend.scripts.mock_server
"""

import asyncio
import json
import random
import time
from datetime import datetime
from typing import Dict, List
from websockets.server import serve
from websockets.exceptions import ConnectionClosed

# Configuration
HOST = "localhost"
PORT = 8000

# Soul activity states
SOUL_STATES = ["ACTIVE", "IDLE", "SPEAKING", "GENERATING", "EXECUTING", "ERROR", "OFFLINE"]

# Sample data for simulation
PRESENCE_TRANSCRIPTS = [
    "I can see you're working on the LUMINA project.",
    "You appear to be focused on the computer screen.",
    "I notice you've been typing for the last few minutes.",
    "Your posture suggests you might need a break soon.",
    "The lighting in the room looks good for video calls.",
    "I detect a friendly expression on your face.",
    "You seem engaged with the current task.",
    "I'm monitoring your environment for any changes.",
]

CHRONICLE_ASSETS = [
    {"type": "image", "prompt": "A futuristic AI interface with glowing glass panels", "style": "digital art"},
    {"type": "image", "prompt": "Three interconnected neural networks in space", "style": "abstract"},
    {"type": "audio", "prompt": "Ambient electronic music with soft pads", "duration": 30},
    {"type": "audio", "prompt": "Voice synthesis saying 'Hello, I am LUMINA'", "duration": 5},
    {"type": "image", "prompt": "A crystalline structure representing consciousness", "style": "3d render"},
]

CONDUCTOR_ACTIONS = [
    {"action": "navigate", "target": "dashboard", "reason": "User requested overview"},
    {"action": "highlight", "target": "soul-orb-presence", "reason": "PRESENCE needs attention"},
    {"action": "show-notification", "target": "CHRONICLE generated new image", "reason": "Asset ready"},
    {"action": "update-layout", "target": "grid", "reason": "Optimizing for screen size"},
    {"action": "focus-soul", "target": "conductor", "reason": "User initiated command"},
]

class MockSoul:
    """Simulates a soul agent with realistic behavior."""

    def __init__(self, soul_type: str):
        self.soul_type = soul_type
        self.state = "IDLE"
        self.activity_level = 0.0
        self.current_task = "Waiting for session"
        self.last_update = datetime.utcnow().isoformat() + "Z"
        self.metadata = {}

    async def simulate(self) -> Dict:
        """Generate a realistic state update for this soul."""
        now = datetime.utcnow()

        # Simulate state transitions
        if self.state == "IDLE":
            if random.random() < 0.3:
                self.state = "ACTIVE"
                self.activity_level = random.uniform(0.3, 0.7)
                self.current_task = self._get_task_for_state()
        elif self.state == "ACTIVE":
            if random.random() < 0.2:
                self.state = random.choice(["SPEAKING", "GENERATING", "EXECUTING"])
                self.activity_level = random.uniform(0.6, 1.0)
                self.current_task = self._get_task_for_state()
            elif random.random() < 0.1:
                self.state = "IDLE"
                self.activity_level = 0.0
                self.current_task = "Idle"
        elif self.state in ["SPEAKING", "GENERATING", "EXECUTING"]:
            if random.random() < 0.3:
                self.state = "ACTIVE"
                self.activity_level = random.uniform(0.4, 0.8)
            elif random.random() < 0.1:
                self.state = "IDLE"
                self.activity_level = 0.0
                self.current_task = "Idle"

        self.last_update = now.isoformat() + "Z"

        return {
            "soul_type": self.soul_type,
            "state": self.state,
            "activity_level": round(self.activity_level, 2),
            "current_task": self.current_task,
            "last_update": self.last_update,
            "metadata": self.metadata
        }

    def _get_task_for_state(self) -> str:
        """Get a realistic task description based on soul type and state."""
        if self.soul_type == "presence":
            if self.state == "SPEAKING":
                return random.choice([
                    "Providing environmental awareness",
                    "Describing visual scene",
                    "Noting user activity",
                    "Sharing observations"
                ])
            return random.choice([
                "Analyzing camera feed",
                "Processing audio stream",
                "Monitoring environment",
                "Detecting objects and faces"
            ])
        elif self.soul_type == "chronicle":
            if self.state == "GENERATING":
                return random.choice([
                    "Generating image from prompt",
                    "Synthesizing audio response",
                    "Creating video composition",
                    "Processing multimedia request"
                ])
            return random.choice([
                "Idle, awaiting request",
                "Reviewing generated assets",
                "Planning next creation",
                "Optimizing output quality"
            ])
        else:  # conductor
            if self.state == "EXECUTING":
                return random.choice([
                    "Navigating to new view",
                    "Updating UI layout",
                    "Coordinating soul activities",
                    "Executing user command"
                ])
            return random.choice([
                "Monitoring user interactions",
                "Planning interface updates",
                "Synchronizing soul states",
                "Ready for commands"
            ])


class MockWebSocketServer:
    """Simulates the LUMINA backend with three soul agents."""

    def __init__(self):
        self.souls: Dict[str, MockSoul] = {
            "presence": MockSoul("presence"),
            "chronicle": MockSoul("chronicle"),
            "conductor": MockSoul("conductor")
        }
        self.session_id = "mock-session-001"
        self.connected_clients: List = []

    async def handle_connection(self, websocket, path: str):
        """Handle incoming WebSocket connections."""
        print(f"New connection: {path}")
        self.connected_clients.append(websocket)

        try:
            # Send initial session state
            await self.send_session_state(websocket)

            # Start simulation loop for this connection
            await self.simulation_loop(websocket)
        except ConnectionClosed:
            print(f"Connection closed: {path}")
            if websocket in self.connected_clients:
                self.connected_clients.remove(websocket)
        except Exception as e:
            print(f"Error in connection {path}: {e}")
            if websocket in self.connected_clients:
                self.connected_clients.remove(websocket)

    async def send_session_state(self, websocket):
        """Send initial session state to newly connected client."""
        session_state = {
            "type": "session_state",
            "session_id": self.session_id,
            "is_active": True,
            "souls": {
                soul_type: {
                    "state": soul.state,
                    "activity_level": soul.activity_level,
                    "current_task": soul.current_task,
                    "last_update": soul.last_update,
                    "metadata": soul.metadata
                }
                for soul_type, soul in self.souls.items()
            },
            "conversation_history": [
                {"role": "system", "content": "LUMINA session started"},
                {"role": "presence", "content": "Hello! I'm PRESENCE, your awareness companion."},
                {"role": "chronicle", "content": "I'm CHRONICLE, your creative storyteller."},
                {"role": "conductor", "content": "And I'm CONDUCTOR, guiding your journey."}
            ],
            "assets_generated": []
        }
        await websocket.send(json.dumps(session_state))

    async def simulation_loop(self, websocket):
        """Main simulation loop that sends periodic updates."""
        counter = 0

        while True:
            try:
                # Update all souls
                soul_updates = {}
                for soul_type, soul in self.souls.items():
                    update = await soul.simulate()
                    soul_updates[soul_type] = update

                    # Occasionally send soul-specific events
                    if random.random() < 0.1:  # 10% chance per cycle
                        await self.send_soul_event(websocket, soul_type, update)

                # Send coordination message periodically
                if counter % 5 == 0:
                    await self.send_coordination_message(websocket, soul_updates)

                counter += 1
                await asyncio.sleep(2.0)  # Update every 2 seconds

            except ConnectionClosed:
                break
            except Exception as e:
                print(f"Simulation error: {e}")
                break

    async def send_soul_event(self, websocket, soul_type: str, update: Dict):
        """Send a soul-specific event message."""
        if soul_type == "presence":
            # Occasionally send perception event
            if update["state"] == "SPEAKING" and random.random() < 0.5:
                message = {
                    "type": "presence_event",
                    "event_type": "perception",
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "data": {
                        "description": random.choice(PRESENCE_TRANSCRIPTS),
                        "confidence": round(random.uniform(0.7, 0.95), 2),
                        "source": random.choice(["camera", "microphone", "environment"])
                    }
                }
                await websocket.send(json.dumps(message))

        elif soul_type == "chronicle":
            # Occasionally generate an asset
            if update["state"] == "GENERATING" and random.random() < 0.3:
                asset_type = random.choice(["image", "audio"])
                asset = {
                    "id": f"asset-{int(time.time())}",
                    "type": asset_type,
                    "url": f"https://mock-cdn.lumina.ai/{asset_type}s/sample-{int(time.time())}.{'png' if asset_type == 'image' else 'mp3'}",
                    "thumbnail_url": f"https://mock-cdn.lumina.ai/{asset_type}s/thumbnails/sample-{int(time.time())}.jpg",
                    "prompt": random.choice(CHRONICLE_ASSETS)["prompt"],
                    "created_at": datetime.utcnow().isoformat() + "Z",
                    "duration": random.choice([None, 30]) if asset_type == "audio" else None
                }
                message = {
                    "type": "chronicle_output",
                    "output_type": asset_type,
                    "data": asset
                }
                await websocket.send(json.dumps(message))

        elif soul_type == "conductor":
            # Occasionally send an action
            if update["state"] == "EXECUTING" and random.random() < 0.4:
                action = random.choice(CONDUCTOR_ACTIONS)
                message = {
                    "type": "conductor_action",
                    "action": action["action"],
                    "target": action["target"],
                    "reason": action["reason"],
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "status": "completed"
                }
                await websocket.send(json.dumps(message))

    async def send_coordination_message(self, websocket, soul_updates: Dict):
        """Send a coordination message summarizing all souls."""
        active_souls = [s for s in soul_updates.values() if s["activity_level"] > 0.3]
        message = {
            "type": "coordination_message",
            "message": f"System status: {len(active_souls)} souls active",
            "active_souls": [s["soul_type"] for s in active_souls],
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        await websocket.send(json.dumps(message))


async def main():
    """Start the mock WebSocket server."""
    server = MockWebSocketServer()

    print(f"Starting LUMINA Mock WebSocket Server on ws://{HOST}:{PORT}")
    print("This server simulates the three soul agents for frontend testing.")
    print("Press Ctrl+C to stop.\n")

    async with serve(server.handle_connection, HOST, PORT):
        await asyncio.Future()  # Run forever


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nMock server stopped.")
