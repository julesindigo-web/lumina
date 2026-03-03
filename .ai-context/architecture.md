# LUMINA Architecture

## System Overview

LUMINA is a sovereign multi-soul AI agent with three parallel consciousness streams:

1. **PRESENCE** - Real-time vision + audio, proactive speech
2. **CHRONICLE** - Multimedia generation (text + image + audio + video)
3. **CONDUCTOR** - Screen understanding + autonomous UI navigation

## Tech Stack

### Backend
- **FastAPI** with WebSocket streaming
- **Google ADK** for multi-agent orchestration
- **Gemini 2.5 Flash Live API** for PRESENCE
- **Gemini 2.5 Pro** for CHRONICLE
- **Gemini 2.5 Flash multimodal** for CONDUCTOR
- **Firestore** for session persistence
- **Redis** for real-time state sync
- **Cloud Pub/Sub** for inter-soul messaging
- **Cloud Storage** for generated media
- **Cloud Run** for serverless deployment
- **Vertex AI** for model serving

### Frontend
- **React 19** + **Vite 6**
- **Tailwind 4** for styling
- **Framer Motion 12** for animations
- **Three.js r168** for aurora particle system
- **WebRTC** for camera + screen capture
- **Web Audio API** for voice visualization

### Infrastructure
- **Terraform** for IaC
- **Google Cloud** as mandatory platform

## Architecture Pattern

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + Vite)                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐   │
│  │   PRESENCE  │  │  CHRONICLE  │  │   CONDUCTOR     │   │
│  │   WebSocket │  │   WebSocket │  │    WebSocket    │   │
│  └─────────────┘  └─────────────┘  └─────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Backend (FastAPI on Cloud Run)             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │          Google ADK Multi-Agent Orchestrator        │   │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────────────────┐ │   │
│  │  │Presence │  │Chronicle│  │    Conductor        │ │   │
│  │  │Agent    │  │Agent    │  │     Agent           │ │   │
│  │  └─────────┘  └─────────┘  └─────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Google Cloud Services                         │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────────────┐ │
│  │Vertex AI│ │Firestore│ │ Pub/Sub │ │ Cloud Storage   │ │
│  └─────────┘ └─────────┘ └─────────┘ └─────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Key Design Decisions

### 1. Three Independent WebSocket Connections
Each soul maintains its own WebSocket stream for specialized real-time communication.

### 2. Shared Redis State
All three souls read/write to Redis for cross-soul coordination without blocking.

### 3. Firestore for Persistent Memory
User context, session history, and generated assets metadata stored in Firestore.

### 4. Cloud Run Serverless
Auto-scaling based on WebSocket connection count. No infrastructure management.

### 5. Sentient Glass UI
Glassmorphism panels that react in real-time to AI state changes via CSS custom properties.

## Data Flow

1. **User activates camera/mic** → Frontend opens WebSocket to PRESENCE
2. **PRESENCE processes** → Publishes events to Pub/Sub topic `presence-events`
3. **CHRONICLE subscribes** → Generates multimedia, publishes to `chronicle-output`
4. **CONDUCTOR subscribes** → Analyzes screen, executes actions
5. **All souls write state** → Redis for real-time, Firestore for persistence
6. **Frontend receives** → Updates UI based on all three streams

## State Management

- **Redis Keys:**
  - `session:{session_id}:state` - Current active soul states
  - `session:{session_id}:presence` - PRESENCE-specific data
  - `session:{session_id}:chronicle` - CHRONICLE outputs
  - `session:{session_id}:conductor` - CONDUCTOR actions

- **Firestore Collections:**
  - `sessions/{session_id}` - Session metadata
  - `sessions/{session_id}/history` - Event timeline
  - `sessions/{session_id}/assets` - Generated media references
  - `users/{user_id}` - User preferences and context

## Security Considerations

- All WebSocket connections require authentication token
- Gemini API keys stored in Secret Manager
- Cloud Storage buckets with IAM restrictions
- Firestore security rules for data isolation
- CORS configured for allowed origins only

## Performance Targets

- WebSocket connection latency: <100ms
- PRESENCE response time: <500ms (interruptible)
- CHRONICLE generation: <2s per output
- CONDUCTOR action execution: <3s
- UI frame rate: 60fps for aurora particles
- Cold start on Cloud Run: <2s

## Monitoring

- Cloud Logging for all services
- Cloud Monitoring dashboards
- Error reporting to Sentry (if needed)
- Custom metrics for:
  - Active sessions count
  - WebSocket connection count
  - Gemini API latency
  - Generation success rate
  - User interruption frequency
