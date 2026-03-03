# LUMINA Backend

Sovereign Multi-Soul AI Agent System built with FastAPI and Google Cloud.

## Architecture

LUMINA consists of three independent "souls" that operate in parallel:

1. **PRESENCE** - Real-time vision + audio, proactive speech using Gemini 2.5 Flash Live
2. **CHRONICLE** - Multimedia generation (text + image + audio + video) using Gemini 2.5 Pro + Imagen 3
3. **CONDUCTOR** - Screen understanding + autonomous UI navigation using Gemini 2.5 Flash multimodal

## Tech Stack

- **Framework**: FastAPI with async/await
- **AI**: Google Gemini 2.5 family (Live, Pro, Flash)
- **Orchestration**: Google ADK (Agent Development Kit)
- **Database**: Firestore (persistent) + Redis (real-time cache)
- **Messaging**: Cloud Pub/Sub for inter-soul communication
- **Storage**: Cloud Storage for generated media
- **TTS**: ElevenLabs Turbo v2.5 + Google Cloud TTS fallback
- **Deployment**: Cloud Run (serverless containers)

## Project Structure

```
backend/
├── app/
│   ├── souls/              # Three soul agents
│   │   ├── presence.py     # Real-time vision + audio
│   │   ├── chronicle.py    # Multimedia generation
│   │   └── conductor.py    # Screen navigation
│   ├── integrations/       # External service clients
│   │   ├── gemini.py       # Gemini API wrappers
│   │   ├── firestore.py    # Firestore client
│   │   ├── redis_client.py # Redis client
│   │   ├── pubsub.py       # Pub/Sub client
│   │   ├── cloud_storage.py # GCS client
│   │   ├── tts.py          # Text-to-speech
│   │   └── imagen.py       # Imagen 3 client
│   ├── services/           # Business logic
│   │   └── session_service.py # Session management
│   ├── models/             # Pydantic data models
│   │   ├── session.py      # Session state
│   │   └── messages.py     # Message schemas
│   ├── core/               # Core utilities
│   │   ├── config.py       # Configuration
│   │   └── logging.py      # Structured logging
│   └── main.py             # FastAPI application
├── tests/                  # Test suite
├── pyproject.toml          # Project dependencies
├── requirements.txt        # Pip requirements
└── .env.example            # Environment template
```

## Setup

### Prerequisites

- Python 3.12+
- Google Cloud project with APIs enabled:
  - Vertex AI
  - Firestore
  - Redis (Memorystore)
  - Pub/Sub
  - Cloud Storage
  - Secret Manager
- Service account key with appropriate permissions

### Installation

```bash
cd backend
pip install -e .[dev]
```

### Configuration

```bash
cp .env.example .env
# Edit .env with your GCP credentials and API keys
```

### Run Locally

```bash
# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Health Check

```bash
curl http://localhost:8000/health
```

## WebSocket Endpoints

- `ws://localhost:8000/ws/presence/{session_id}` - PRESENCE soul
- `ws://localhost:8000/ws/chronicle/{session_id}` - CHRONICLE soul
- `ws://localhost:8000/ws/conductor/{session_id}` - CONDUCTOR soul

## REST API

- `POST /api/sessions` - Create new session
- `GET /api/sessions/{session_id}` - Get session state
- `POST /api/sessions/{session_id}/end` - End session

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_models.py
```

## Deployment

### Cloud Run

```bash
# Build and deploy
gcloud run deploy lumina-backend \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_CLOUD_PROJECT=your-project
```

### Terraform

Infrastructure is defined in Terraform (see `infra/` directory).

```bash
cd infra
terraform init
terraform plan
terraform apply
```

## Monitoring

- Structured JSON logs to Cloud Logging
- Metrics to Cloud Monitoring
- Error tracking (integrate Sentry if needed)

## Development Guidelines

- **Type Safety**: All code must be type-annotated
- **Async**: Use async/await for all I/O operations
- **Error Handling**: Comprehensive try/except with logging
- **Testing**: Write tests for new features (target 80%+ coverage)
- **Security**: Never hardcode secrets, validate all inputs
- **Performance**: Optimize for <100ms latency on WebSocket messages

## License

MIT
