# Mock WebSocket Server

Simulates the LUMINA backend with three soul agents for frontend development and integration testing.

## Usage

```bash
# Install dependencies (if not already installed)
pip install websockets

# Run the mock server
python -m backend.scripts.mock_server
```

Or using the console script (after `pip install -e .`):

```bash
lumina-mock-server
```

## What It Does

The mock server simulates the three LUMINA soul agents:

- **PRESENCE**: Sends perception events about the user's environment
- **CHRONICLE**: Generates mock assets (images, audio) periodically
- **CONDUCTOR**: Sends action commands and navigation updates

It connects to `ws://localhost:8000` and expects connections to:
- `ws://localhost:8000/ws/presence/{session_id}`
- `ws://localhost:8000/ws/chronicle/{session_id}`
- `ws://localhost:8000/ws/conductor/{session_id}`

## Message Types

The server sends the following message types:

### `session_state`
Initial state when a WebSocket connection is established. Contains:
- `session_id`: Mock session identifier
- `is_active`: Session active status
- `souls`: Dict of all three souls with their current state
- `conversation_history`: Initial conversation with introductions
- `assets_generated`: List of generated assets (initially empty)

### `presence_event`
Sent by PRESENCE soul when it has something to report.
- `event_type`: "perception"
- `data`: `{ description, confidence, source }`

### `chronicle_output`
Sent by CHRONICLE soul when it generates an asset.
- `output_type`: "image" or "audio"
- `data`: Asset object with `id`, `type`, `url`, `thumbnail_url`, `prompt`, `created_at`, `duration`

### `conductor_action`
Sent by CONDUCTOR soul when it executes an action.
- `action`: e.g., "navigate", "highlight", "show-notification", "update-layout", "focus-soul"
- `target`: Target element or view
- `reason`: Explanation of why the action was taken
- `status`: "completed"

### `coordination_message`
Periodic system status updates.
- `message`: Human-readable status
- `active_souls`: List of currently active soul types
- `timestamp`: When the message was sent

## Simulation Behavior

- Each soul has a state machine: IDLE → ACTIVE → (SPEAKING/GENERATING/EXECUTING) → IDLE
- Activity level ranges from 0.0 (idle) to 1.0 (fully active)
- Updates are sent every 2 seconds
- Random events (perceptions, asset generation, actions) occur with 10-30% probability per cycle
- The simulation runs indefinitely until the connection is closed

## Development Workflow

1. Start the mock server in one terminal:
   ```bash
   cd backend
   python -m backend.scripts.mock_server
   ```

2. Start the frontend dev server in another terminal:
   ```bash
   cd frontend
   npm run dev
   ```

3. Open `http://localhost:5173` in your browser

4. The frontend will connect to the mock server and display simulated soul activity

## Transitioning to Real Backend

When ready to use the real Gemini-powered backend:

1. Update `frontend/.env`:
   ```
   VITE_WS_URL=ws://localhost:8000  # Change to your production URL
   ```

2. Start the real FastAPI server instead:
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. Set up GCP credentials and environment variables as described in `backend/.env.example`

## Notes

- The mock server uses `websockets` library, not FastAPI. It's a standalone simulation.
- All timestamps are in UTC ISO format with 'Z' suffix.
- Asset URLs are mock CDN URLs; they won't actually load images/audio.
- The simulation is deterministic enough for UI testing but includes randomness for variety.
- Press `Ctrl+C` to stop the server.
