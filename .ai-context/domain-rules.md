# Domain Rules — LUMINA

## Business Rules

### 1. Three Souls, One Agent
- All three souls (PRESENCE, CHRONICLE, CONDUCTOR) must operate simultaneously
- Each soul has independent WebSocket connection
- Cross-soul coordination via Pub/Sub and Redis
- If one soul fails, others continue (graceful degradation)

### 2. Proactive Behavior
- PRESENCE must speak without being prompted (after initial activation)
- CHRONICLE generates content continuously based on camera feed
- CONDUCTOR waits for voice commands but can suggest actions
- No "press button to start" - AI initiates interaction

### 3. Dual Vision
- Camera feed: physical world perception
- Screen capture: digital world understanding
- Both feeds processed in parallel
- AI correlates events across both domains

### 4. Zero Keystrokes
- User never types commands
- All input via voice or natural gestures (future)
- All output via voice + automatic screen actions
- No keyboard shortcuts, no text input required

### 5. Sentient Glass
- All UI panels are "alive" and respond to AI state
- Glass properties (glow, blur, color) change based on active soul
- Particle system reacts to audio input
- Micro-interactions on every user interaction

## Technical Domain Rules

### Gemini API Usage

#### PRESENCE (Gemini 2.5 Flash Live)
- Use `liveAsync` mode for real-time streaming
- System prompt defines proactive behavior
- Audio input: user's voice + environmental sounds
- Video input: camera feed at 15fps
- Text output: proactive speech + perception annotations
- Must support interruption (user can cut off AI)

#### CHRONICLE (Gemini 2.5 Pro)
- Standard generateContent for multimodal output
- Input: camera frame + PRESENCE context + user speech
- Output: JSON with `text`, `image_prompt`, `audio_script`, `video_plan`
- Imagen 3 integration for image generation
- TTS for audio narration
- FFmpeg for video highlight reels

#### CONDUCTOR (Gemini 2.5 Flash multimodal)
- Input: screen capture + user command + PRESENCE context
- Output: structured action plan with coordinates, clicks, typing
- Must parse UI elements visually (no DOM access)
- Action execution via Puppeteer-like automation
- Confirmation before sensitive actions (delete, send, purchase)

### Google Cloud Services

#### Cloud Run
- Containerized FastAPI application
- Minimum instances: 1 (avoid cold starts)
- Maximum instances: 100 (auto-scale)
- CPU: 2 vCPU, Memory: 4GiB
- Concurrency: 80 WebSocket connections per instance

#### Firestore
- Database: `lumina-prod` (create via Terraform)
- Collections: `sessions`, `users`, `assets`
- Indexes: Composite for query patterns
- TTL: Sessions expire after 24h

#### Redis
- Memorystore for Redis (Basic tier for dev, Standard for prod)
- Used for: session state, real-time coordination, rate limiting
- Keys with TTL: 1 hour for session data

#### Pub/Sub
- Topics: `presence-events`, `chronicle-output`, `conductor-actions`
- Subscriptions: Each soul subscribes to relevant topics
- Message retention: 7 days
- Exactly-once delivery

#### Cloud Storage
- Bucket: `lumina-assets-{project-id}`
- Folders: `sessions/{session_id}/images`, `videos`, `audio`
- Lifecycle: Delete after 30 days (unless archived)
- CDN: Enable for fast delivery

### WebRTC Constraints

- Camera: 720p at 15fps (balance quality vs bandwidth)
- Screen capture: 1080p at 10fps (UI readable)
- Audio: 16kHz mono, Opus codec
- ICE servers: Google STUN/TURN
- Bandwidth adaptation: Dynamic quality adjustment

### Three.js Aurora System

- 2400 particles in 3D space
- Each particle has:
  - Position (x, y, z)
  - Color (based on soul affinity)
  - Velocity (affected by audio)
  - Size (0.5-2px)
- Audio reactivity: FFT analysis drives particle movement
- Performance: Target 60fps on integrated GPU
- Responsive: Adjust particle count on mobile

### Framer Motion Animations

All animations use spring physics:
- `type: "spring"`, `stiffness: 300`, `damping: 30`
- Stagger delays: 50ms between items
- Layout animations: `layoutId` for shared elements
- Gestures: Drag, tap, hover with appropriate feedback

## Edge Cases

### Network Interruption
- WebSocket reconnect with exponential backoff
- Queue messages during disconnect
- State recovery from Redis on reconnect

### Gemini API Failure
- Fallback to cached response if available
- Retry with jitter (max 3 attempts)
- Graceful degradation: show error, continue with reduced functionality

### Camera Permission Denied
- Show helpful error message
- Offer screen-only mode (CONDUCTOR still works)
- Don't block entire app

### High Load
- Redis connection pooling
- Gemini API rate limiting (10 RPM per project)
- Queue management for generation requests
- Scale Cloud Run instances automatically

## Compliance

- **GDPR**: No personal data stored without consent
- **HIPAA**: No medical data (avoid health contexts)
- **Data Retention**: Sessions auto-delete after 24h
- **User Control**: Clear "Stop Everything" button that terminates all processing

## Testing Strategy

### Unit Tests
- Each soul agent in isolation
- Redis state management
- Pub/Sub message handling
- Gemini API wrappers

### Integration Tests
- WebSocket connection lifecycle
- Cross-soul message flow
- Firestore persistence
- Cloud Storage upload/download

### E2E Tests
- Full user session: camera → PRESENCE → CHRONICLE → CONDUCTOR
- Multi-soul coordination
- Error recovery scenarios

### Performance Tests
- Load test: 100 concurrent WebSocket connections
- Measure: latency, memory usage, CPU
- Identify bottlenecks in Gemini API calls

## Deployment Pipeline

1. **Build**: Docker image with all dependencies
2. **Test**: Run full test suite
3. **Lint**: Code quality checks
4. **Terraform**: Plan and apply infrastructure changes
5. **Deploy**: Cloud Run with new revision
6. **Smoke Test**: Verify deployment health
7. **Monitor**: Check logs and metrics

## Monitoring Alerts

- WebSocket connection failure rate > 5%
- Gemini API error rate > 1%
- Cloud Run instance count > 80 (scaling issue)
- Firestore latency > 100ms
- Redis memory usage > 80%

## Cost Optimization

- Cloud Run min instances: 1 (dev), 2 (prod)
- Use preemptible VMs for batch processing (video encoding)
- Cloud Storage lifecycle rules to delete old assets
- Firestore in Datastore mode for lower cost
- Set budget alerts at $500, $1000, $2000
