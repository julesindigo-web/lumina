# LUMINA Frontend

Sovereign Multi-Soul AI Agent Interface

## Tech Stack

- **React 19** - UI framework
- **Vite 6** - Build tool and dev server
- **TypeScript** - Type safety
- **Tailwind CSS 4** - Utility-first styling
- **Framer Motion 12** - Spring physics animations
- **Three.js r168** - 3D graphics (aurora particle system)
- **Zustand 5** - Global state management
- **Lucide React** - Icon library

## Getting Started

### Prerequisites

- Node.js 20+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env
```

### Development

```bash
# Start dev server
npm run dev

# Open http://localhost:5173 in your browser
```

### Build

```bash
# Production build
npm run build

# Preview production build
npm run preview
```

### Testing

```bash
# Unit tests
npm test

# UI tests
npm run test:ui

# Coverage
npm run test:coverage
```

### Linting

```bash
npm run lint
```

## Project Structure

```
src/
├── components/          # React components
│   ├── AuroraBackground.tsx  # Three.js particle system
│   ├── SoulOrb.tsx          # Soul activity indicator
│   ├── GlassPanel.tsx       # Glassmorphism container
│   ├── GlassCard.tsx        # Glassmorphism card
│   ├── CameraFeed.tsx       # WebRTC camera component
│   ├── VoiceWaveform.tsx    # Audio visualization
│   ├── MessageLog.tsx       # Conversation history
│   ├── ActionLog.tsx        # CONDUCTOR actions
│   └── ConnectionStatus.tsx # Soul connection status
├── hooks/               # Custom React hooks
│   ├── useWebSocket.ts      # WebSocket connection
│   ├── useWebRTC.ts         # Camera/screen/audio capture
│   └── useAudioAnalyzer.ts  # Web Audio API analysis
├── stores/              # Zustand state stores
│   ├── sessionStore.ts      # Session state
│   └── soulStore.ts         # Soul activity state
├── services/            # API and WebSocket clients
│   └── websocket.ts        # WebSocket service
├── styles/              # Global styles
│   └── globals.css          # Tailwind + Sentient Glass
├── App.tsx              # Main application component
└── main.tsx            # React entry point
```

## Sentient Glass Design System

The UI uses a custom "Sentient Glass" theme that responds to the three AI souls:

- **PRESENCE** (Solar Gold): `oklch(0.75 0.18 35)`
- **CHRONICLE** (Nebula Magenta): `oklch(0.65 0.22 310)`
- **CONDUCTOR** (Arctic Cyan): `oklch(0.70 0.15 200)`

### Glassmorphism

```css
.glass {
  background: rgba(13, 17, 23, 0.75);
  backdrop-filter: blur(20px) saturate(180%) brightness(1.1);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
}
```

### Aurora Background

The background features a Three.js particle system with 2400 particles that blend colors based on soul activity levels. The particles move with Perlin noise and fade in/out for a living, breathing effect.

## WebSocket Integration

The frontend connects to three WebSocket endpoints:

- `/ws/presence/{session_id}` - Real-time camera/audio streaming
- `/ws/chronicle/{session_id}` - Multimedia generation events
- `/ws/conductor/{session_id}` - Action plans and execution

Messages are automatically routed to the appropriate stores and UI updates.

## WebRTC

The app uses WebRTC for:

- Camera capture (`getUserMedia` with video constraints)
- Screen sharing (`getDisplayMedia`)
- Audio capture with echo cancellation and noise suppression

All streams are sent to the PRESENCE soul via WebSocket binary messages.

## State Management

Zustand stores manage:

- **SessionStore**: Session ID, user ID, permissions, conversation history, generated assets
- **SoulStore**: Connection state, activity levels, current tasks for each soul

Both stores persist to localStorage for session recovery.

## Environment Variables

- `VITE_WS_URL` - WebSocket server URL (default: `ws://localhost:8000`)

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

Requires:
- WebSocket
- WebRTC (getUserMedia, getDisplayMedia)
- Web Audio API
- WebGL 2.0 (for Three.js aurora)

## Performance

- Three.js uses instanced rendering for 2400 particles at 60fps
- WebSocket auto-reconnect with exponential backoff
- Audio analysis runs at 60fps with requestAnimationFrame
- Zustand stores are memoized to prevent unnecessary re-renders

## License

MIT
