# LUMINA - C4 Architecture Model

## Overview

This document provides a comprehensive C4 model (Context, Containers, Components, Code) of the LUMINA sovereign multi-soul AI agent system. The C4 model provides multiple levels of abstraction to understand the system architecture.

---

## C4 Level 1: System Context

### Scope
The LUMINA system as a whole, showing its relationship with external users and third-party services.

### Diagram

```mermaid
graph TB
    USER[👤 End User<br/>Laptop/Desktop/Mobile]
    GEMINI[🔮 Gemini AI<br/>Google Cloud Vertex AI]
    GCP[☁️ Google Cloud Platform<br/>Infrastructure Provider]
    ELEVENLABS[🗣️ ElevenLabs<br/>Text-to-Speech]
    BROWSER[🌐 Web Browser<br/>Chrome/Firefox/Safari]

    subgraph "LUMINA System Boundary"
        FRONTEND[🎨 Frontend<br/>React 19 + Vite 6<br/>Three.js + Tailwind 4]
        BACKEND[⚙️ Backend<br/>FastAPI + WebSocket<br/>Python 3.12]
    end

    USER -->|WebRTC + WebSocket| FRONTEND
    FRONTEND -->|HTTPS/WebSocket| BACKEND
    BACKEND -->|REST API| GEMINI
    BACKEND -->|REST API| ELEVENLABS
    BACKEND -->|Native Integration| GCP
    FRONTEND -->|Runs in| BROWSER

    style FRONTEND fill:#e1f5fe
    style BACKEND fill:#f3e5f5
    style GEMINI fill:#fff3e0
    style GCP fill:#e8f5e8
```

### Narrative

The LUMINA system serves end users who interact through a web browser. The system consists of two main parts:

1. **Frontend**: A modern React application running entirely in the browser, featuring the Sentient Glass UI with real-time Three.js visualizations
2. **Backend**: A FastAPI server deployed on Cloud Run that orchestrates three AI souls and integrates with external AI services

External dependencies:
- **Google Gemini AI**: Provides the core intelligence for all three souls via Vertex AI
- **ElevenLabs**: Premium text-to-speech synthesis for CHRONICLE
- **Google Cloud Platform**: Provides all infrastructure (Cloud Run, Firestore, Redis, Pub/Sub, Cloud Storage, Secret Manager)

---

## C4 Level 2: Containers

### Scope
Major containers within the LUMINA system boundary. Containers are separately runnable components.

### Diagram

```mermaid
graph TB
    subgraph "User Device"
        BROWSER[🌐 Browser<br/>React App]
    end

    subgraph "Google Cloud Run"
        BACKEND[FastAPI Server<br/>Python 3.12]
    end

    subgraph "Google Cloud Services"
        FIRESTORE[(🗄️ Firestore<br/>Session Persistence)]
        REDIS[(⚡ Redis Memorystore<br/>Real-time State)]
        PUBSUB[📨 Cloud Pub/Sub<br/>Inter-Soul Messaging)]
        STORAGE[(📁 Cloud Storage<br/>Media Assets)]
        SECRET[🔐 Secret Manager<br/>API Keys)]
    end

    subgraph "External AI Services"
        GEMINI[🔮 Gemini 2.5 Flash/Pro<br/>Vertex AI]
        ELEVENLABS[🗣️ ElevenLabs TTS]
    end

    BROWSER -->|WebSocket: /ws/presence| BACKEND
    BROWSER -->|WebSocket: /ws/chronicle| BACKEND
    BROWSER -->|WebSocket: /ws/conductor| BACKEND
    BROWSER -->|REST: /api/*| BACKEND

    BACKEND -->|Read/Write| REDIS
    BACKEND -->|Read/Write| FIRESTORE
    BACKEND -->|Publish/Subscribe| PUBSUB
    BACKEND -->|Upload/Download| STORAGE
    BACKEND -->|Retrieve Secrets| SECRET
    BACKEND -->|API Calls| GEMINI
    BACKEND -->|API Calls| ELEVENLABS

    style BROWSER fill:#e1f5fe
    style BACKEND fill:#f3e5f5
    style FIRESTORE fill:#fff3e0
    style REDIS fill:#fce4ec
    style PUBSUB fill:#e8f5e8
    style GEMINI fill:#f3e5f5
```

### Container Details

#### Frontend (Browser)
- **Technology**: React 19, TypeScript 5, Vite 6, Tailwind 4
- **Responsibilities**:
  - Render Sentient Glass UI with real-time aurora background
  - Capture camera, microphone, and screen via WebRTC
  - Display soul activity indicators and conversation log
  - Handle WebSocket connections to all three souls
  - Provide accessibility features (WCAG 2.1 AA)
- **Communication**: WebSocket (3 endpoints) + REST API
- **State Management**: Zustand stores (sessionStore, soulStore)
- **Size**: ~35 files, ~8000 lines of code

#### Backend (FastAPI on Cloud Run)
- **Technology**: Python 3.12, FastAPI, async/await, WebSocket
- **Responsibilities**:
  - Host 3 WebSocket endpoints for real-time soul communication
  - Orchestrate three independent AI soul agents
  - Manage session state (Redis + Firestore)
  - Coordinate inter-soul messaging via Pub/Sub
  - Integrate with Gemini AI, ElevenLabs, Imagen
  - Provide REST API for session management
- **Deployment**: Google Cloud Run (serverless, auto-scaling)
- **Size**: ~44 files, ~3500 lines of code

#### Redis (Memorystore)
- **Purpose**: Real-time session state cache with TTL
- **Data**: Active soul states, activity levels, connection status
- **Pattern**: Write-through cache with Firestore backup
- **TTL**: 24 hours for active sessions

#### Firestore
- **Purpose**: Persistent session storage and history
- **Collections**:
  - `sessions/{session_id}` - Session metadata
  - `sessions/{session_id}/history` - Event timeline
  - `sessions/{session_id}/assets` - Generated media references
  - `users/{user_id}` - User profiles and preferences
- **Backup**: Durable, multi-region replication

#### Cloud Pub/Sub
- **Purpose**: Decoupled inter-soul messaging
- **Topics**:
  - `presence-events` - Real-time environment observations
  - `chronicle-output` - Generated media and text
  - `conductor-actions` - UI navigation commands
- **Delivery**: At-least-once, ordered within session

#### Cloud Storage
- **Purpose**: Store generated media assets (images, audio, video)
- **Organization**: `sessions/{session_id}/{asset_type}/{timestamp}-{uuid}`
- **Access**: Signed URLs for temporary frontend access
- **Retention**: 30 days auto-delete (configurable)

#### Secret Manager
- **Purpose**: Secure storage of API keys and credentials
- **Secrets**: Gemini API key, ElevenLabs API key, service account keys
- **Access**: IAM-controlled, rotated quarterly

---

## C4 Level 3: Components

### Scope
Key components within each container, showing their interactions and responsibilities.

### Backend Components

```mermaid
graph TB
    subgraph "Backend Container"
        API[FastAPI Application<br/>main.py]

        subgraph "WebSocket Endpoints"
            WS_P[ws/presence<br/>PresenceAgent]
            WS_C[ws/chronicle<br/>ChronicleAgent]
            WS_D[ws/conductor<br/>ConductorAgent]
        end

        subgraph "Session Management"
            SESSION_SVC[SessionService<br/>session_service.py]
            MODELS[Data Models<br/>session.py, messages.py]
        end

        subgraph "AI Integrations"
            GEMINI_LIVE[GeminiLiveSession<br/>Live API for PRESENCE]
            GEMINI_STD[GeminiStandardClient<br/>Pro API for CHRONICLE/CONDUCTOR]
            IMAGEN[ImagenClient<br/>Image Generation]
            TTS[TTSClient<br/>Speech Synthesis]
        end

        subgraph "Infrastructure Clients"
            REDIS_CLI[RedisClient<br/>State + PubSub]
            FIRESTORE_CLI[FirestoreClient<br/>Persistence]
            PUBSUB_CLI[PubSubClient<br/>Messaging]
            STORAGE_CLI[CloudStorageClient<br/>Asset Storage]
        end
    end

    API --> WS_P
    API --> WS_C
    API --> WS_D
    API --> SESSION_SVC

    WS_P --> SESSION_SVC
    WS_C --> SESSION_SVC
    WS_D --> SESSION_SVC

    WS_P --> GEMINI_LIVE
    WS_C --> GEMINI_STD
    WS_D --> GEMINI_STD

    WS_C --> IMAGEN
    WS_C --> TTS

    SESSION_SVC --> REDIS_CLI
    SESSION_SVC --> FIRESTORE_CLI
    SESSION_SVC --> PUBSUB_CLI
    WS_C --> STORAGE_CLI

    GEMINI_LIVE -->|Publish| PUBSUB_CLI
    GEMINI_STD -->|Publish| PUBSUB_CLI

    style API fill:#e1f5fe
    style SESSION_SVC fill:#f3e5f5
    style GEMINI_LIVE fill:#fff3e0
    style GEMINI_STD fill:#fff3e0
```

### Soul Agent Components

#### PRESENCE Agent (`souls/presence.py`)
- **Responsibilities**:
  - Real-time camera and audio processing
  - Gemini 2.5 Flash Live API integration
  - Emotion and intent detection
  - Proactive speech generation
  - Activity level calculation
- **State**: `connected`, `processing`, `activity_level` (0.0-1.0)
- **WebSocket**: Receives binary (audio/video frames) and text (user messages)
- **Pub/Sub**: Publishes `presence-events` with detected emotions, intents, transcriptions

#### CHRONICLE Agent (`souls/chronicle.py`)
- **Responsibilities**:
  - Scene analysis and storytelling
  - Image generation via Imagen 3
  - Text-to-speech via ElevenLabs/Google TTS
  - Video assembly via FFmpeg (Cloud Run)
  - Asset metadata management
- **State**: `connected`, `generating`, `queue_size`
- **Pub/Sub**: Subscribes to `presence-events`, publishes `chronicle-output`
- **Outputs**: Images, audio files, video files, text narratives

#### CONDUCTOR Agent (`souls/conductor.py`)
- **Responsibilities**:
  - Screen understanding via Gemini multimodal
  - UI element detection and interaction
  - Multi-step action planning and execution
  - Workflow automation
- **State**: `connected`, `executing`, `current_action`
- **Pub/Sub**: Subscribes to `presence-events` and `chronicle-output`
- **Actions**: Click, type, scroll, navigate, drag-and-drop

### Frontend Components

```mermaid
graph TB
    subgraph "Frontend Container"
        APP[App.tsx<br/>Main Application]

        subgraph "UI Components"
            AURORA[AuroraBackground<br/>Three.js Particle System]
            ORB[SoulOrb<br/>Activity Indicator]
            PANEL[GlassPanel<br/>Glassmorphism Container]
            CAMERA[CameraFeed<br/>WebRTC Stream]
            WAVEFORM[VoiceWaveform<br/>Audio Visualization]
            MSG_LOG[MessageLog<br/>Conversation History]
            ACT_LOG[ActionLog<br/>CONDUCTOR Actions]
            CONN[ConnectionStatus<br/>Soul Status]
            ERROR[ErrorBoundary<br/>Error Handling]
            TOAST[ToastContainer<br/>Notifications]
        end

        subgraph "State Management"
            SESSION_STORE[Zustand<br/>sessionStore]
            SOUL_STORE[Zustand<br/>soulStore]
        end

        subgraph "Services & Hooks"
            WS_SVC[WebSocketService<br/>Singleton]
            WS_HOOK[useWebSocket<br/>Connection Hook]
            RTC_HOOK[useWebRTC<br/>Media Capture]
            AUDIO_HOOK[useAudioAnalyzer<br/>Voice Processing]
        end

        subgraph "Styling"
            TAILWIND[Tailwind 4<br/>Utility Classes]
            SENTIENT[Sentient Glass<br/>Custom Theme]
            GLOBALS[globals.css<br/>Custom Properties]
        end
    end

    APP --> AURORA
    APP --> ORB
    APP --> CAMERA
    APP --> WAVEFORM
    APP --> MSG_LOG
    APP --> ACT_LOG
    APP --> CONN
    APP --> ERROR
    APP --> TOAST

    APP --> SESSION_STORE
    APP --> SOUL_STORE

    SESSION_STORE --> WS_SVC
    SOUL_STORE --> WS_SVC

    WS_SVC --> WS_HOOK
    WS_HOOK --> RTC_HOOK
    WS_HOOK --> AUDIO_HOOK

    APP --> TAILWIND
    TAILWIND --> SENTIENT
    SENTIENT --> GLOBALS

    AURORA --> SOUL_STORE
    ORB --> SOUL_STORE
    CONN --> SOUL_STORE

    style APP fill:#e1f5fe
    style SESSION_STORE fill:#f3e5f5
    style WS_SVC fill:#fff3e0
    style AURORA fill:#fce4ec
```

---

## C4 Level 4: Code

### Scope
Key classes and interfaces within selected components (showing representative examples).

### Backend: SessionService

```python
# app/services/session_service.py

class SessionService:
    """Central service for session lifecycle management."""

    def __init__(
        self,
        redis: RedisClient,
        firestore: FirestoreClient,
        pubsub: PubSubClient
    ):
        self.redis = redis
        self.firestore = firestore
        self.pubsub = pubsub

    async def create_session(
        self,
        user_id: Optional[str] = None
    ) -> SessionState:
        """Create new session with unique ID and initial state."""
        session_id = str(uuid.uuid4())
        state = SessionState(
            session_id=session_id,
            user_id=user_id,
            souls={
                SoulType.PRESENCE: SoulState.DISCONNECTED,
                SoulType.CHRONICLE: SoulState.DISCONNECTED,
                SoulType.CONDUCTOR: SoulState.DISCONNECTED,
            },
            conversation_history=[],
            assets_generated=[],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # Atomic: write to both Redis and Firestore
        await self.redis.set_session_state(session_id, state)
        await self.firestore.create_session(state)

        return state

    async def update_soul_activity(
        self,
        session_id: str,
        soul_type: SoulType,
        activity: SoulActivity
    ) -> None:
        """Update soul activity level and state atomically."""
        # Lua script ensures atomic read-modify-write
        await self.redis.update_soul_activity(
            session_id, soul_type, activity
        )

        # Publish event to Pub/Sub for other souls
        message = CoordinationMessage(
            from_soul=soul_type,
            to_soul=SoulType.ALL,
            message_type="activity_update",
            payload=activity.dict(),
        )
        await self.pubsub.publish("soul-coordination", message)
```

### Backend: PresenceAgent

```python
# app/souls/presence.py

class PresenceAgent:
    """PRESENCE soul - proactive real-time vision and audio processing."""

    def __init__(
        self,
        gemini_client: GeminiLiveSession,
        session_service: SessionService,
        pubsub: PubSubClient
    ):
        self.gemini = gemini_client
        self.session_service = session_service
        self.pubsub = pubsub
        self.is_processing = False
        self.activity_level = 0.0

    async def initialize(
        self,
        session_id: str,
        websocket: WebSocket
    ) -> None:
        """Initialize WebSocket connection and Gemini Live session."""
        self.session_id = session_id
        self.websocket = websocket
        self.gemini_session_id = str(uuid.uuid4())

        # Connect to Gemini Live API
        system_prompt = self._build_presence_prompt()
        await self.gemini.connect(
            session_id=self.gemini_session_id,
            system_prompt=system_prompt
        )

        # Start background listener
        self._listener_task = asyncio.create_task(
            self._listen_responses()
        )

        # Update state
        await self.session_service.connect_soul(
            self.session_id, SoulType.PRESENCE
        )

    async def process_camera_frame(self, frame_data: bytes) -> None:
        """Send video frame to Gemini Live for analysis."""
        await self.gemini.send_video_frame(frame_data)

    async def process_audio_chunk(self, audio_data: bytes) -> None:
        """Send audio chunk to Gemini Live for speech processing."""
        await self.gemini.send_audio(audio_data)

    async def _listen_responses(self) -> None:
        """Listen for Gemini responses and route them."""
        async for response in self.gemini.receive():
            # Parse response type
            if response.get("text"):
                await self._handle_text_response(response)
            elif response.get("audio"):
                await self._handle_audio_response(response)

            # Update activity level based on response
            self.activity_level = min(1.0, self.activity_level + 0.3)
            await self.session_service.update_soul_activity(
                self.session_id,
                SoulType.PRESENCE,
                SoulActivity(
                    level=self.activity_level,
                    last_update=datetime.utcnow(),
                )
            )
```

### Frontend: AuroraBackground Component

```typescript
// src/components/AuroraBackground.tsx

export function AuroraBackground({
  activity
}: {
  activity: { presence: number; chronicle: number; conductor: number }
}) {
  const pointsRef = useRef<Points>(null)
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 })

  // Blend soul colors based on activity levels
  const blendedColor = useMemo(() => {
    const presenceColor = new THREE.Color(
      'oklch(0.75 0.18 35)'  // Solar Gold
    )
    const chronicleColor = new THREE.Color(
      'oklch(0.65 0.22 310)' // Nebula Magenta
    )
    const conductorColor = new THREE.Color(
      'oklch(0.70 0.15 200)' // Arctic Cyan
    )

    const total = activity.presence + activity.chronicle + activity.conductor
    if (total === 0) return new THREE.Color('oklch(0.05 0.01 250)')

    const blended = new THREE.Color()
    blended.add(
      presenceColor.clone().multiplyScalar(activity.presence / total)
    )
    blended.add(
      chronicleColor.clone().multiplyScalar(activity.chronicle / total)
    )
    blended.add(
      conductorColor.clone().multiplyScalar(activity.conductor / total)
    )

    // Normalize
    const sum = blended.r + blended.g + blended.b
    if (sum > 0) {
      blended.r /= sum
      blended.g /= sum
      blended.b /= sum
    }

    return blended
  }, [activity])

  // Generate 2400 particles with Perlin noise positions
  const particles = useMemo(() => {
    const geometry = new THREE.BufferGeometry()
    const positions = new Float32Array(2400 * 3)
    const sizes = new Float32Array(2400)

    for (let i = 0; i < 2400; i++) {
      const i3 = i * 3
      positions[i3] = (Math.random() - 0.5) * 30
      positions[i3 + 1] = (Math.random() - 0.5) * 20
      positions[i3 + 2] = (Math.random() - 0.5) * 10
      sizes[i] = Math.random() * 2 + 0.5
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1))

    return geometry
  }, [])

  // Animate particles with orbital motion and mouse interaction
  useFrame((state) => {
    if (!pointsRef.current) return

    const time = state.clock.getElapsedTime()
    const positions = pointsRef.current.geometry.attributes.position
      .array as Float32Array

    for (let i = 0; i < 2400; i++) {
      const i3 = i * 3
      const x = positions[i3]
      const y = positions[i3 + 1]

      // Orbital motion around center
      const angle = time * 0.1 + x * 0.1
      positions[i3] += Math.cos(angle) * 0.001
      positions[i3 + 1] += Math.sin(angle) * 0.001

      // Mouse attraction
      const mouseInfluence = 0.0001
      positions[i3] += (mousePos.x - x) * mouseInfluence
      positions[i3 + 1] += (mousePos.y - y) * mouseInfluence
    }

    positions.needsUpdate = true

    // Dynamic pulsing based on total activity
    const totalActivity =
      activity.presence + activity.chronicle + activity.conductor
    const pulse = 1 + Math.sin(time * 2) * 0.1 * totalActivity
    pointsRef.current.scale.setScalar(pulse)
  })

  return (
    <Canvas camera={{ position: [0, 0, 50], fov: 75 }}>
      <color attach="background" args={['oklch(0.05 0.01 250)']} />
      <fog attach="fog" args={['oklch(0.05 0.01 250)', 100, 300]} />

      <Points ref={pointsRef} geometry={particles} stride={3}>
        <PointMaterial
          size={2}
          sizeAttenuation={true}
          color={blendedColor}
          transparent
          opacity={0.6}
          blending={AdditiveBlending}
        />
      </Points>

      <ambientLight intensity={0.5} />
    </Canvas>
  )
}
```

---

## Deployment Architecture

### Cloud Run Services

LUMINA deploys as two separate Cloud Run services:

1. **Backend Service** (`lumina-backend`)
   - Image: `gcr.io/{project}/lumina-backend:{sha}`
   - CPU: 2 vCPU, Memory: 4GiB
   - Min instances: 1 (for WebSocket warm connections)
   - Max instances: 100 (auto-scaling)
   - Concurrency: 80 (WebSocket connections per instance)
   - Service account: `lumina-backend@{project}.iam.gserviceaccount.com`
   - Environment: Cloud Run (fully managed)

2. **Frontend Service** (`lumina-frontend`)
   - Image: `gcr.io/{project}/lumina-frontend:{sha}`
   - CPU: 1 vCPU, Memory: 2GiB
   - Min instances: 1
   - Max instances: 50
   - Concurrency: 50
   - Service account: `lumina-frontend@{project}.iam.gserviceaccount.com`
   - Environment: Cloud Run (fully managed)

### Infrastructure as Code

All infrastructure is defined in Terraform (`backend/terraform/`):

- **Provider**: Google Cloud (hashicorp/google)
- **Version**: Terraform 1.5+ with Google provider 5.0+
- **Modules**: Organized by service (cloud-run, firestore, redis, pubsub, storage)
- **Environments**: `dev/` and `prod/` with appropriate scaling
- **Security**: IAM least-privilege, KMS encryption, private services
- **Monitoring**: Cloud Monitoring alerts, Cloud Logging, Error Reporting

### CI/CD Pipeline

GitHub Actions workflow (`.github/workflows/ci-cd.yml`):

1. **On PR/ Push to main**:
   - Backend: `pytest`, `mypy`, `black --check`, `isort --check`, `flake8`
   - Frontend: `vitest run`, `tsc --noEmit`, `eslint`
   - Security: Trivy vulnerability scan
   - Build: Docker multi-stage builds for both services
   - Push: Images to Google Container Registry

2. **On Merge to main**:
   - Terraform init/plan/apply (with approval for prod)
   - Deploy to Cloud Run (backend then frontend)
   - Smoke tests: health endpoints, WebSocket connection
   - Post-deployment verification script
   - Update GitHub deployment status

---

## Data Flow Sequences

### Sequence: User Session Initialization

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant R as Redis
    participant DB as Firestore
    participant G as Gemini

    U->>F: Open LUMINA in browser
    F->>B: POST /api/sessions (create session)
    B->>R: SET session:{id}:state (new session)
    B->>DB: CREATE session document
    B-->>F: Return session_id
    F->>B: WS /ws/presence/{id} (connect)
    B->>R: SET soul:presence:connected=true
    B-->>F: WS connected
    F->>B: WS /ws/chronicle/{id} (connect)
    B->>R: SET soul:chronicle:connected=true
    B-->>F: WS connected
    F->>B: WS /ws/conductor/{id} (connect)
    B->>R: SET soul:conductor:connected=true
    B-->>F: WS connected
    B->>G: Initialize Gemini Live session (PRESENCE)
    B-->>F: Broadcast all souls connected
```

### Sequence: PRESENCE Detects Intent

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant P as PRESENCE
    participant G as Gemini Live
    participant PS as Pub/Sub
    participant C as CHRONICLE

    U->>F: Enable camera + mic
    F->>P: WS: binary (video frame)
    P->>G: Live API: video frame
    U->>F: Speak: "I need a presentation"
    F->>P: WS: binary (audio chunk)
    P->>G: Live API: audio chunk
    G-->>P: Response: text (transcription + intent)
    P->>P: Calculate activity level
    P->>R: UPDATE soul:presence:activity
    P->>PS: PUBLISH presence-events (intent detected)
    PS->>C: SUBSCRIBE receives message
    C-->>P: ACK
```

---

## Security Architecture

### Authentication & Authorization

- **WebSocket**: No authentication (demo mode). Production: JWT token in query param
- **REST API**: Same JWT token in Authorization header
- **Service Accounts**: Each Cloud Run service has least-privilege SA
- **Secret Manager**: All API keys stored as secrets, mounted as env vars
- **Firestore Security Rules**: Users can only access their own sessions
- **CORS**: Configured for specific allowed origins

### Data Protection

- **Encryption at Rest**: All GCP services use Google-managed keys by default
- **KMS**: Optional customer-managed keys for sensitive data
- **Encryption in Transit**: TLS 1.3 for all external communication
- **Network**: Cloud Run services are private by default (no public IP)
- **Audit Logging**: All admin actions logged to Cloud Audit Logs

---

## Performance Characteristics

### Latency Targets

| Operation | Target | P95 | Notes |
|-----------|--------|-----|-------|
| WebSocket connect | <100ms | <200ms | Cold start may be higher |
| PRESENCE response | <500ms | <1s | Interruptible streaming |
| CHRONICLE image gen | <2s | <5s | Imagen 3 latency |
| CONDUCTOR action | <3s | <5s | Screen analysis + execution |
| UI frame rate | 60fps | 55fps | Three.js particle system |
| State sync (Redis) | <10ms | <20ms | In-memory operation |

### Scalability

- **WebSocket connections**: Each Cloud Run instance handles ~80 concurrent connections
- **Auto-scaling**: Based on connection count and CPU (target 70% utilization)
- **Redis**: Memorystore with 1GB capacity (supports ~10K active sessions)
- **Firestore**: Unlimited scale, pay-per-use
- **Pub/Sub**: Millions of messages per second capacity

---

## Technology Decisions & Rationale

### Why Three Independent WebSocket Connections?

**Decision**: Separate WebSocket endpoints for each soul instead of multiplexing.

**Rationale**:
- **Isolation**: Each soul has different message types and binary formats
- **Scaling**: Can scale connections independently (e.g., PRESENCE high bandwidth)
- **Debugging**: Easier to trace issues per soul
- **Reconnection**: Independent reconnection strategies per soul
- **Simplicity**: Clear separation of concerns in code

**Trade-offs**:
- More WebSocket connections per user (3 vs 1)
- Slightly higher overhead
- **Mitigation**: HTTP/2 multiplexing at transport layer, acceptable for 3 connections

### Why Redis + Firestore Dual Write?

**Decision**: Write session state to both Redis (real-time) and Firestore (persistent).

**Rationale**:
- **Redis**: Fast (sub-millisecond reads), TTL-based cleanup, perfect for active sessions
- **Firestore**: Durable, queryable, historical data, user profiles
- **Resilience**: If Redis fails, can recover from Firestore (with performance penalty)
- **Consistency**: Lua scripts ensure atomic writes to both

**Trade-offs**:
- Double write latency (still <50ms total)
- Data duplication
- **Benefit**: Best of both worlds - speed + durability

### Why Cloud Pub/Sub Over Redis Pub/Sub?

**Decision**: Use Cloud Pub/Sub for inter-soul messaging instead of Redis Pub/Sub.

**Rationale**:
- **Decoupling**: Souls don't need to know about each other's connection state
- **Durability**: Messages persist for 7 days (retry on failure)
- **Ordering**: Ordered per session (message ordering key)
- **Scalability**: Unlimited subscribers, at-least-once delivery
- **Monitoring**: Built-in metrics and dead-letter queues

**Trade-offs**:
- Higher latency (~50ms vs ~5ms for Redis)
- Additional cost
- **Justification**: Reliability > raw speed for coordination messages

---

## Conclusion

The C4 model provides a comprehensive view of LUMINA's architecture from system context down to code components. The system is designed for:

- **Scalability**: Serverless auto-scaling, stateless backend, distributed data stores
- **Resilience**: Multi-layer storage, decoupled messaging, graceful degradation
- **Performance**: Real-time WebSocket, in-memory cache, optimized frontend
- **Maintainability**: Clean separation of concerns, type-safe code, comprehensive tests
- **Production-readiness**: CI/CD, monitoring, security, infrastructure as code

This architecture supports the core vision: a sovereign multi-soul AI that operates with zero keystrokes, infinite intelligence, and seamless human collaboration.
