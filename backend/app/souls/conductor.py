"""
CONDUCTOR Soul — Screen understanding and autonomous UI navigation.

Sees the screen through screenshot, understands UI, and performs actions.
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.integrations.gemini import GeminiStandardClient
from app.integrations.pubsub import pubsub_client
from app.integrations.redis_client import redis_client
from app.models.messages import ConductorAction, UIAction
from app.models.session import SoulActivity, SoulState, SoulType
from app.services.session_service import session_service

logger = get_logger(__name__)
settings = get_settings()


class ConductorAgent:
    """
    CONDUCTOR soul agent.
    
    Responsibilities:
    - Understand screen layout from screenshots
    - Plan UI actions based on user commands
    - Execute actions (click, type, scroll, navigate)
    - Publish action logs
    - Coordinate with other souls
    """

    def __init__(self):
        self._gemini: Optional[GeminiStandardClient] = None
        self._session_id: Optional[str] = None
        self._running = False
        self._tasks: list[asyncio.Task] = []
        self._pending_actions: List[UIAction] = []

    async def initialize(
        self,
        session_id: str,
    ) -> None:
        """
        Initialize CONDUCTOR agent.
        
        Args:
            session_id: Session identifier
        """
        self._session_id = session_id
        
        # Initialize Gemini Flash client
        self._gemini = GeminiStandardClient(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_region,
            model_name=settings.gemini_model_conductor,
        )
        await self._gemini.initialize()
        
        # Update session state
        await session_service.connect_soul(session_id, SoulType.CONDUCTOR)
        await session_service.update_soul_activity(
            session_id,
            SoulType.CONDUCTOR,
            SoulState.IDLE,
            activity_level=0.1,
            current_task="Ready to act",
        )
        
        logger.info("CONDUCTOR agent initialized", extra={"session_id": session_id})

    async def process_screen(
        self,
        screenshot_data: bytes,
        user_command: Optional[str] = None,
    ) -> ConductorAction:
        """
        Analyze screen and plan actions.
        
        Args:
            screenshot_data: Raw screenshot bytes (PNG)
            user_command: User's voice command (if any)
            
        Returns:
            ConductorAction with planned actions
        """
        if not self._gemini:
            raise RuntimeError("CONDUCTOR not initialized")
        
        await session_service.update_soul_activity(
            self._session_id,
            SoulType.CONDUCTOR,
            SoulState.ACTIVE,
            activity_level=0.7,
            current_task="Analyzing screen...",
        )
        
        try:
            # Build prompt for screen understanding
            prompt = self._build_conductor_prompt(user_command or "What should I do?")
            
            # In a real implementation, we would:
            # 1. Encode screenshot as base64
            # 2. Send to Gemini multimodal
            # For now, use text-only (would need vision model)
            
            response = await self._gemini.generate(
                prompt=prompt,
                temperature=0.3,  # Lower temperature for precise actions
                max_output_tokens=2048,
            )
            
            # Parse action plan
            actions = self._parse_action_plan(response)
            
            # Create action message
            action_msg = ConductorAction(
                message_id=str(uuid.uuid4()),
                session_id=self._session_id,
                source_soul="conductor",
                plan_id=str(uuid.uuid4()),
                actions=actions,
                status="planning",
                user_command=user_command,
            )
            
            # Publish to Pub/Sub
            await pubsub_client.publish(
                "conductor-actions",
                action_msg,
            )
            
            # Add to conversation
            await session_service.add_conversation_entry(
                self._session_id,
                role="conductor",
                content=f"Planned {len(actions)} actions",
                metadata={"plan_id": action_msg.plan_id},
            )
            
            logger.info(
                "CONDUCTOR plan created",
                extra={"session_id": self._session_id, "actions": len(actions)},
            )
            
            return action_msg
            
        finally:
            await session_service.update_soul_activity(
                self._session_id,
                SoulType.CONDUCTOR,
                SoulState.IDLE,
                activity_level=0.1,
                current_task="Waiting...",
            )

    def _build_conductor_prompt(self, user_command: str) -> str:
        """
        Build prompt for CONDUCTOR screen analysis.
        
        Args:
            user_command: What user wants to do
            
        Returns:
            Prompt for Gemini
        """
        prompt = f"""You are LUMINA CONDUCTOR — the soul that sees the screen and acts.

You see screenshots of the user's computer. You understand UI elements. You perform actions by clicking, typing, scrolling.

User command: "{user_command}"

Your task: Plan the exact sequence of actions needed to fulfill this command.

Respond with JSON (no markdown):
{{
  "actions": [
    {{
      "action_id": "unique_id",
      "action_type": "click|type|scroll|navigate|hotkey",
      "coordinates": {{"x": 0.5, "y": 0.3}},  // normalized 0-1
      "element_description": "What element to interact with",
      "text_input": "Text to type (if action_type is 'type')",
      "url": "URL to navigate to (if action_type is 'navigate')"
    }}
  ]
}}

Guidelines:
- Coordinates: x=0 left→1 right, y=0 top→1 bottom
- Click: Use for buttons, links, checkboxes
- Type: Use for text input fields (include text_input)
- Scroll: Use coordinates to indicate scroll direction/amount
- Navigate: Use url field
- Hotkey: Use element_description for key combo like "Ctrl+S"
- Be precise: coordinates should be center of element
- Order matters: list actions in execution order

Example for "open Google Calendar":
{{
  "actions": [
    {{
      "action_id": "1",
      "action_type": "click",
      "coordinates": {{"x": 0.5, "y": 0.1}},
      "element_description": "Browser address bar"
    }},
    {{
      "action_id": "2",
      "action_type": "type",
      "coordinates": {{"x": 0.5, "y": 0.1}},
      "element_description": "Enter URL",
      "text_input": "calendar.google.com"
    }},
    {{
      "action_id": "3",
      "action_type": "hotkey",
      "element_description": "Press Enter"
    }}
  ]
}}

Now plan the actions."""
        
        return prompt

    def _parse_action_plan(self, response: str) -> List[UIAction]:
        """
        Parse Gemini response into list of UI actions.
        
        Args:
            response: Raw text from Gemini
            
        Returns:
            List of UIAction objects
        """
        try:
            # Extract JSON
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            
            if json_start != -1 and json_end != -1:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
                actions_data = data.get("actions", [])
            else:
                actions_data = []
            
            # Convert to UIAction objects
            actions = []
            for i, action_data in enumerate(actions_data):
                action = UIAction(
                    action_id=action_data.get("action_id", f"action_{i}"),
                    action_type=action_data.get("action_type", "click"),
                    coordinates=action_data.get("coordinates"),
                    element_description=action_data.get("element_description"),
                    text_input=action_data.get("text_input"),
                    url=action_data.get("url"),
                    status="pending",
                )
                actions.append(action)
            
            return actions
            
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(
                "Failed to parse CONDUCTOR response",
                extra={"error": str(e), "response": response[:200]},
            )
            return []

    async def start_processing(self) -> None:
        """Start listening for commands."""
        if not self._session_id:
            raise RuntimeError("CONDUCTOR not initialized")
        
        self._running = True
        
        # Subscribe to conductor actions (for executing plans)
        await pubsub_client.subscribe(
            "conductor-actions",
            self._execute_action_plan,
        )
        
        # Start heartbeat
        heartbeat_task = asyncio.create_task(self._heartbeat())
        self._tasks.append(heartbeat_task)
        
        logger.info("CONDUCTOR processing started", extra={"session_id": self._session_id})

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
            await session_service.disconnect_soul(self._session_id, SoulType.CONDUCTOR)
        
        logger.info("CONDUCTOR processing stopped", extra={"session_id": self._session_id})

    async def handle_user_command(self, command: str) -> ConductorAction:
        """
        Handle user voice command.
        
        Args:
            command: User's spoken command
            
        Returns:
            ConductorAction with planned actions
        """
        logger.info(
            "CONDUCTOR received command",
            extra={"session_id": self._session_id, "command": command[:100]},
        )
        
        # For now, we'll simulate screen analysis
        # In production, this would capture screenshot and analyze
        # For this MVP, we'll create a placeholder action
        
        action = UIAction(
            action_id=str(uuid.uuid4()),
            action_type="click",
            coordinates={"x": 0.5, "y": 0.5},
            element_description=f"Execute: {command}",
            status="pending",
        )
        
        plan = ConductorAction(
            message_id=str(uuid.uuid4()),
            session_id=self._session_id,
            source_soul="conductor",
            plan_id=str(uuid.uuid4()),
            actions=[action],
            status="planning",
            user_command=command,
        )
        
        # Publish plan
        await pubsub_client.publish("conductor-actions", plan)
        
        # Add to conversation
        await session_service.add_conversation_entry(
            self._session_id,
            role="conductor",
            content=f"Planning action for: {command}",
        )
        
        return plan

    async def _execute_action_plan(self, plan: ConductorAction) -> None:
        """
        Execute a CONDUCTOR action plan.
        
        Args:
            plan: ConductorAction to execute
        """
        logger.info(
            "Executing CONDUCTOR plan",
            extra={"session_id": self._session_id, "plan_id": plan.plan_id},
        )
        
        # Update status
        plan.status = "executing"
        plan.current_action_index = 0
        
        for i, action in enumerate(plan.actions):
            plan.current_action_index = i
            action.status = "executing"
            action.started_at = datetime.utcnow()
            
            try:
                # Simulate action execution
                # In production, this would use Puppeteer/Playwright to control mouse/keyboard
                await self._execute_single_action(action)
                
                action.status = "completed"
                action.completed_at = datetime.utcnow()
                
            except Exception as e:
                logger.error(
                    "Action execution failed",
                    extra={"action_id": action.action_id, "error": str(e)},
                )
                action.status = "failed"
                action.error = str(e)
                
                # Could implement retry logic here
                break
        
        # Final status
        plan.status = "completed" if all(a.status == "completed" for a in plan.actions) else "failed"
        
        logger.info(
            "CONDUCTOR plan completed",
            extra={"session_id": self._session_id, "plan_id": plan.plan_id, "status": plan.status},
        )

    async def _execute_single_action(self, action: UIAction) -> None:
        """
        Execute a single UI action.
        
        Args:
            action: UIAction to execute
        """
        # This is a simulation
        # In production, would use:
        # - PyAutoGUI for desktop automation
        # - Puppeteer/Playwright for browser automation
        # - Platform-specific APIs
        
        logger.debug(
            "Executing action",
            extra={
                "action_id": action.action_id,
                "type": action.action_type,
                "description": action.element_description,
            },
        )
        
        # Simulate execution time
        await asyncio.sleep(0.5)
        
        # In real implementation:
        # if action.action_type == "click":
        #     x = int(action.coordinates["x"] * screen_width)
        #     y = int(action.coordinates["y"] * screen_height)
        #     pyautogui.click(x, y)
        # elif action.action_type == "type":
        #     pyautogui.typewrite(action.text_input)
        # etc.

    async def _heartbeat(self) -> None:
        """Send periodic heartbeat."""
        while self._running:
            await asyncio.sleep(30)
            
            if self._session_id:
                await session_service.update_soul_activity(
                    self._session_id,
                    SoulType.CONDUCTOR,
                    SoulState.IDLE,
                    activity_level=0.1,
                )


# Global agent instance (per session)
conductor_agent: Optional[ConductorAgent] = None
