# LUMINA - Sovereign Multi-Soul AI Agent System

> **Zero Keystrokes. Infinite Intelligence.**

LUMINA is a revolutionary AI agent system featuring three independent souls that collaborate in real-time to create a seamless, anticipatory user experience. Built for the Gemini Live Agent Challenge, LUMINA demonstrates the future of human-AI interaction.

## 🌟 Features

### Three Independent Souls

- **PRESENCE**: Proactive real-time vision and audio processing
  - Continuous camera and microphone monitoring
  - Real-time emotion and intent detection
  - Live transcription and context awareness
  - Gemini 2.5 Flash Live API integration

- **CHRONICLE**: Multimedia generation and storytelling
  - Scene description and analysis
  - Image generation with Imagen 3
  - Text-to-speech with ElevenLabs
  - Video creation and editing

- **CONDUCTOR**: Screen navigation and action orchestration
  - UI element detection and interaction
  - Automated workflow execution
  - Multi-step action planning
  - Real-time screen understanding

### Sentient Glass UI

A living, breathing interface that responds to AI state:

- **Adaptive Color**: Background aurora shifts based on active soul (Solar Gold, Nebula Magenta, Arctic Cyan)
- **Glassmorphism**: Multi-layer glass panels with dynamic borders and glows
- **Particle System**: 2400-particle aurora with Perlin noise, orbital motion, and mouse interaction
- **Micro-interactions**: Hover effects, emergence animations, audio-responsive elements

### Zero-Keystroke Experience

LUMINA anticipates your needs and acts autonomously:

- Speaks first with contextual awareness
- Takes initiative based on environment
- Seamless camera, microphone, and screen sharing
- No manual prompting required

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React 19)                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │   Aurora    │  │   SoulOrb   │  │  Message    │       │
│  │  Background │  │   Activity  │  │    Log      │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
│         │                │                  │              │
│         └────────────────┼──────────────────┘              │
│                          │ WebSocket (3 endpoints)         │
└──────────────────────────┼─────────────────────────────────┘
                           │
┌──────────────────────────┼─────────────────────────────────┐
│                    Backend (FastAPI)                       │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  WebSocket Endpoints:                               │  │
│  │  • /ws/presence/{session_id}                       │  │
│  │  • /ws/chronicle/{session_id}                      │  │
│  │  • /ws/conductor/{session_id}                      │  │
│  └─────────────────────────────────────────────────────┘  │
│         │                  │                  │            │
│  ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐     │
│  │   PRESENCE  │  │ CHRONICLE   │  │ CONDUCTOR   │     │
│  │   Agent     │  │   Agent     │  │   Agent     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
│         │                  │                  │            │
│         └──────────────────┼──────────────────┘            │
│                            │ Pub/Sub                      │
│  ┌─────────────────────────▼─────────────────────────────┐│
│  │  Session Service (Redis + Firestore)                 ││
│  │  • Real-time state (Redis)                           ││
│  │  • Persistent storage (Firestore)                    ││
│  └───────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────┼─────────────────────────────────┐
│              Google Cloud Platform                        │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │  Cloud Run │  │  Firestore │  │   Redis    │        │
│  │  (Backend) │  │  (Database)│  │ (Memorystore)│      │
│  └────────────┘  └────────────┘  └────────────┘        │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │  Cloud Run │  │   Pub/Sub  │  │  Cloud     │        │
│  │  (Frontend)│  │ (Messaging)│  │  Storage   │        │
│  └────────────┘  └────────────┘  └────────────┘        │
└───────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- **Node.js** 20+ and npm
- **Python** 3.12+
- **Docker** and Docker Compose
- **Google Cloud Platform** account with billing enabled
- **Gemini API key** from [Google AI Studio](https://aistudio.google.com/)
- **ElevenLabs API key** from [ElevenLabs](https://elevenlabs.io/)

### Local Development

1. **Clone the repository**

```bash
git clone <repository-url>
cd lumina
```

2. **Set up backend**

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run tests
pytest tests/

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

3. **Set up frontend**

```bash
cd ../frontend

# Install dependencies
npm ci

# Configure environment
cp .env.example .env.local
# Edit .env.local with your backend URL

# Start development server
npm run dev
```

4. **Open your browser**

Navigate to `http://localhost:5173` (Vite default) or the port shown in terminal.

### Using Mock Mode (No API Keys Required)

For development without API keys, use the mock server:

```bash
# Terminal 1: Start mock WebSocket server
cd backend/scripts
python mock_server.py

# Terminal 2: Start backend (with MOCK_GEMINI=true)
cd backend
MOCK_GEMINI=true uvicorn app.main:app --reload

# Terminal 3: Start frontend
cd frontend
npm run dev
```

The mock server simulates Gemini responses, allowing full UI testing without API credentials.

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Type Checking

```bash
# Backend
cd backend
mypy app/

# Frontend
cd frontend
npx tsc --noEmit
```

### Linting

```bash
# Backend
cd backend
flake8 app/

# Frontend
cd frontend
npm run lint
```

## 🚢 Deployment

### One-Command Deployment

```bash
cd backend/scripts
chmod +x deploy.sh
./deploy.sh --env=dev
```

This will:
1. Run all tests
2. Build Docker images
3. Push to Google Container Registry
4. Deploy infrastructure with Terraform
5. Deploy to Cloud Run
6. Run verification checks

### Manual Deployment

See [backend/terraform/DEPLOYMENT.md](backend/terraform/DEPLOYMENT.md) for detailed instructions.

## 📁 Project Structure

```
lumina/
├── .ai-context/              # AI context and memory files
│   ├── architecture.md       # Architecture decisions
│   ├── preferences.md        # User preferences
│   ├── domain-rules.md       # Domain-specific rules
│   ├── debt-tracker.md       # Technical debt tracking
│   └── decision-history.md   # Decision log
├── .github/
│   └── workflows/
│       └── ci-cd.yml         # GitHub Actions CI/CD
├── backend/
│   ├── app/
│   │   ├── core/             # Configuration and logging
│   │   ├── integrations/     # External service clients
│   │   ├── models/           # Data models
│   │   ├── services/         # Business logic
│   │   ├── souls/            # Three AI souls
│   │   └── utils/            # Utilities
│   ├── scripts/
│   │   ├── deploy.sh         # Automated deployment
│   │   ├── verify-deployment.sh
│   │   └── mock_server.py    # Development mock server
│   ├── terraform/            # Infrastructure as Code
│   │   ├── environments/
│   │   │   ├── dev/
│   │   │   └── prod/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── versions.tf
│   │   ├── .terraformignore
│   │   ├── README.md
│   │   └── DEPLOYMENT.md
│   ├── tests/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── hooks/            # Custom React hooks
│   │   ├── services/         # API clients
│   │   ├── stores/           # Zustand state
│   │   ├── styles/           # Global CSS
│   │   └── tests/            # Frontend tests
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── package.json
│   └── .env.example
├── Blueprint/
│   └── lumina.md             # Original project blueprint
├── README.md                  # This file
└── LICENSE
```

## 🔧 Configuration

### Environment Variables

**Backend (.env)**

```env
PROJECT_ID=your-gcp-project-id
REGION=us-central1
REDIS_HOST=localhost
REDIS_PORT=6379
STORAGE_BUCKET=lumina-assets-YYYY
GEMINI_API_KEY=your-gemini-key
ELEVENLABS_API_KEY=your-elevenlabs-key
CORS_ORIGINS=*
LOG_LEVEL=INFO
MOCK_GEMINI=false  # Set to true for development without API keys
```

**Frontend (.env.local)**

```env
VITE_BACKEND_URL=http://localhost:8080
```

## 📊 Monitoring & Observability

### Cloud Monitoring

After deployment, access monitoring:

1. Go to [GCP Console → Monitoring](https://console.cloud.google.com/monitoring)
2. View dashboards for:
   - Cloud Run request latency and error rates
   - Redis memory usage and connections
   - Firestore operation counts
   - Pub/Sub message backlog

### Logs

```bash
# Backend logs
gcloud run services logs tail lumina-backend-xxxx --region us-central1

# Frontend logs
gcloud run services logs tail lumina-frontend-xxxx --region us-central1

# All LUMINA logs
gcloud logging read "resource.type=cloud_run_revision AND labels.service_name:lumina" --limit=50
```

### Alerts

Alert policies are automatically created for:
- High P95 latency (> 1s backend, > 2s frontend)
- High error rates (> 5%)
- Redis memory usage (> 80%)
- Firestore write latency (> 100ms)

## 🔒 Security

- **Service Accounts**: Least-privilege IAM roles
- **Secrets**: API keys stored in Secret Manager
- **Network**: Redis in VPC, Cloud Run with VPC connector
- **Encryption**: Cloud Storage encrypted with KMS
- **CORS**: Configurable allowed origins

## 💰 Cost Optimization

- **Scale to zero**: Dev environments scale to 0 when not in use
- **Smallest instances**: 512MiB backend, 256MiB frontend
- **Redis Basic tier**: 1GB for dev, 4GB STANDARD_HA for prod
- **Storage lifecycle**: Auto-delete assets after 30 days
- **Pub/Sub retention**: 60s minimum to reduce storage costs

**Estimated monthly costs:**
- Dev: $60-100 (scale to zero)
- Prod: $200-400 (always warm, larger resources)

## 🧠 AI Models

- **Gemini 2.5 Flash Live**: Real-time audio/video streaming for PRESENCE
- **Gemini 2.5 Pro**: Multimodal generation for CHRONICLE
- **Imagen 3**: High-quality image generation
- **ElevenLabs TTS**: Natural voice synthesis

## 📝 License

[Your License Here]

## 🙏 Acknowledgments

- Built for the [Gemini Live Agent Challenge](https://google.com/gemini-agent-challenge)
- Powered by Google Cloud Platform and Vertex AI
- UI inspired by the Sentient Glass design system

## 📞 Support

For issues, questions, or contributions:
- GitHub Issues: [Create an issue](<repository-url>/issues)
- Documentation: See [backend/terraform/DEPLOYMENT.md](backend/terraform/DEPLOYMENT.md)
- Email: [your-email@example.com](mailto:your-email@example.com)

---

**Built with ❤️ by the LUMINA Team**

*Zero keystrokes. Infinite intelligence. The future of human-AI collaboration.*
