# Decision History

## 2026-03-03 — Project Kickoff

### Decision 1: Backend Framework — FastAPI
**Rationale**: Modern, async-native, excellent WebSocket support, automatic OpenAPI docs, type-safe with Pydantic.
**Alternatives**: Flask (too basic), Django (too heavy), Node.js (Python preferred for Gemini SDK)
**Impact**: All backend code uses FastAPI with async/await

### Decision 2: Frontend Framework — React 19 + Vite 6
**Rationale**: Latest stable, excellent ecosystem, Vite for fast HMR, React 19 features (actions, optimistic updates)
**Alternatives**: Next.js (too opinionated for this use case), Svelte (smaller ecosystem)
**Impact**: Frontend uses React with functional components and hooks

### Decision 3: Styling — Tailwind 4
**Rationale**: Utility-first, perfect for glassmorphism, JIT compilation, consistent design tokens
**Alternatives**: CSS Modules (too verbose), Styled Components (runtime overhead)
**Impact**: All styles via Tailwind classes, custom config for Sentient Glass

### Decision 4: Animation — Framer Motion 12
**Rationale**: Spring physics, gesture support, layout animations, React integration
**Alternatives**: GSAP (imperative API), CSS transitions (limited)
**Impact**: All UI animations use Framer Motion

### Decision 5: 3D Graphics — Three.js r168
**Rationale**: Industry standard, excellent performance, large community
**Alternatives**: Pixi.js (2D only), raw WebGL (too low-level)
**Impact**: Aurora particle system in Three.js

### Decision 6: State Management — Zustand
**Rationale**: Minimal, fast, no boilerplate, works with React 19
**Alternatives**: Redux (too verbose), Context API (not enough for complex state)
**Impact**: Global state for WebSocket connections, UI state, soul activity

### Decision 7: Real-time Backend — WebSocket + Redis
**Rationale**: True real-time, bidirectional, Redis for cross-instance state sharing
**Alternatives**: Server-Sent Events (unidirectional), HTTP polling (inefficient)
**Impact**: Three independent WebSocket connections, Redis pub/sub for coordination

### Decision 8: Multi-Agent Orchestration — Google ADK
**Rationale**: Purpose-built for multi-agent systems, integrates with Gemini, handles routing
**Alternatives**: Custom orchestration (reinventing wheel), LangChain (overkill)
**Impact**: ADK agents for each soul, workflow definitions

### Decision 9: Database — Firestore
**Rationale**: Serverless, scales automatically, integrates with GCP, real-time listeners available
**Alternatives**: PostgreSQL (needs Cloud SQL), MongoDB (no GCP integration)
**Impact**: Session data, user profiles, asset metadata in Firestore

### Decision 10: Caching/State — Redis (Memorystore)
**Rationale**: Sub-millisecond latency, pub/sub for real-time coordination, GCP managed
**Alternatives**: Memcached (no pub/sub), Firestore (too slow for real-time)
**Impact**: Active session state, cross-soul messaging

### Decision 11: Message Bus — Cloud Pub/Sub
**Rationale**: GCP native, reliable delivery, decouples services
**Alternatives**: Redis pub/sub (no persistence), Kafka (too heavy)
**Impact**: Inter-soul communication via topics

### Decision 12: Media Storage — Cloud Storage
**Rationale**: Cheap, scalable, CDN integration, lifecycle management
**Alternatives**: Firebase Storage (same backend, less control), S3 (not GCP)
**Impact**: Generated images, audio, video stored in GCS

### Decision 13: Deployment — Cloud Run
**Rationale**: Serverless containers, auto-scaling, pay-per-use, WebSocket support
**Alternatives**: GKE (too complex), App Engine (limited), Compute Engine (too manual)
**Impact**: Backend deployed as container, scales to zero

### Decision 14: Infrastructure as Code — Terraform
**Rationale**: Industry standard, GCP provider, state management, plan/apply workflow
**Alternatives**: Deployment Manager (GCP-specific, less flexible), Pulumi (Python but smaller community)
**Impact**: All GCP resources defined in Terraform

### Decision 15: CI/CD — GitHub Actions
**Rationale**: Integrated with GitHub, matrix testing, secrets management
**Alternatives**: Cloud Build (GCP native but less flexible), Jenkins (too old)
**Impact**: Automated testing and deployment pipeline

### Decision 16: Testing Stack
- **Unit**: pytest + pytest-asyncio + pytest-mock
- **Integration**: pytest with real services (test GCP projects)
- **E2E**: Playwright for browser automation
- **Property**: Hypothesis for algorithmic testing
**Impact**: Comprehensive test coverage required

### Decision 17: Code Quality
- **Formatting**: Black (Python), Prettier (TypeScript)
- **Linting**: flake8 (Python), ESLint (TypeScript)
- **Type Checking**: mypy (Python), TypeScript compiler (TS)
- **Security**: bandit (Python), npm audit (TS)
**Impact**: All code must pass quality gates before commit

### Decision 18: Sentient Glass Implementation
**Rationale**: CSS custom properties updated via JavaScript based on soul state
**Implementation**:
- CSS variables: `--soul-presence`, `--soul-chronicle`, `--soul-conductor` (0-1 activity levels)
- Glass panels use `rgba(255,255,255, calc(0.04 + 0.1 * var(--soul-presence)))`
- JavaScript updates CSS variables in real-time from WebSocket data
**Impact**: UI responds instantly to AI state changes

### Decision 19: Aurora Particle System
**Rationale**: Three.js PointsMaterial with custom shader for glow
**Implementation**:
- 2400 particles in BufferGeometry
- Vertex shader: position + size attenuation
- Fragment shader: radial gradient with soul color mixing
- Audio reactivity via Web Audio API FFT
**Impact**: Living background that breathes with AI

### Decision 20: Three.js Audio Reactivity
**Rationale**: Web Audio API AnalyserNode for FFT
**Implementation**:
- Capture audio from microphone and AI output
- FFT size 256 for frequency data
- Map frequency bands to particle velocity
- Smooth with exponential moving average
**Impact**: Particles dance to the conversation

## Open Questions (To Be Researched)

1. **WebSocket scaling on Cloud Run**: Need to verify 80 connections per instance limit
2. **Gemini Live API quota**: Check rate limits for 1000 concurrent sessions
3. **Three.js performance on mobile**: Test particle count scaling
4. **Terraform GCP project creation**: Can Terraform create new project or use existing?
5. **ElevenLabs API latency**: Measure for real-time voice generation

## Research Needed

- [ ] Cloud Run WebSocket connection limits and best practices
- [ ] Gemini 2.5 Flash Live API pricing and quotas
- [ ] Three.js performance optimization techniques for 60fps
- [ ] Firestore vs Firestore in Datastore mode cost comparison
- [ ] Redis Memorystore connection pooling for async Python
