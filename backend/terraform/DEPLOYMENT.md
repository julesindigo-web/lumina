# LUMINA Deployment Guide

Complete step-by-step guide for deploying LUMINA to Google Cloud Platform.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Pre-Deployment Setup](#pre-deployment-setup)
3. [Build Docker Images](#build-docker-images)
4. [Deploy Infrastructure](#deploy-infrastructure)
5. [Post-Deployment Configuration](#post-deployment-configuration)
6. [Verification](#verification)
7. [Troubleshooting](#troubleshooting)
8. [Production Hardening](#production-hardening)

---

## Prerequisites

### Required Accounts and Tools

- **Google Cloud Platform** account with billing enabled
- **gcloud CLI** (latest version)
- **Terraform** >= 1.5.0
- **Docker** with BuildKit enabled
- **Node.js** 20+ (for frontend build)
- **Python** 3.12+ (for backend build)

### GCP Project Setup

1. Create a new GCP project or use existing:
   ```bash
   gcloud projects create lumina-YYYY --name="LUMINA"
   ```

2. Set project ID:
   ```bash
   gcloud config set project lumina-YYYY
   ```

3. Enable billing:
   ```bash
   gcloud beta billing projects link lumina-YYYY --billing-account=XXXXXX
   ```

4. Enable required APIs (Terraform will also do this):
   ```bash
   gcloud services enable \
     cloudresourcemanager.googleapis.com \
     serviceusage.googleapis.com \
     run.googleapis.com \
     cloudbuild.googleapis.com \
     artifactregistry.googleapis.com \
     firestore.googleapis.com \
     redis.googleapis.com \
     pubsub.googleapis.com \
     storage.googleapis.com \
     secretmanager.googleapis.com \
     iam.googleapis.com \
     monitoring.googleapis.com \
     logging.googleapis.com
   ```

---

## Pre-Deployment Setup

### 1. Clone and Prepare Repository

```bash
git clone <your-repo-url>
cd lumina
git checkout main
git pull
```

### 2. Create Service Accounts (Optional - Terraform can create)

Terraform will create service accounts automatically. If you prefer manual creation:

```bash
# Backend service account
gcloud iam service-accounts create lumina-backend-sa \
  --display-name="LUMINA Backend Service Account"

# Frontend service account
gcloud iam service-accounts create lumina-frontend-sa \
  --display-name="LUMINA Frontend Service Account"
```

### 3. Get API Keys

#### Gemini API Key (Optional - can use service account)

If using API key method (simpler for dev):

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Create API key
3. Save to environment variable or Secret Manager

#### ElevenLabs API Key

1. Sign up at [ElevenLabs](https://elevenlabs.io/)
2. Get API key from profile
3. Save to environment variable or Secret Manager

### 4. Configure Environment Variables

Create `.env` files (for local testing) and prepare Terraform variables.

**Backend `.env`** (copy from `.env.example`):
```env
PROJECT_ID=your-project-id
REGION=us-central1
REDIS_HOST=localhost
REDIS_PORT=6379
FIRESTORE_EMULATOR_HOST=
PUBSUB_EMULATOR_HOST=
STORAGE_BUCKET=lumina-assets-YYYY
GEMINI_API_KEY=your-key
ELEVENLABS_API_KEY=your-key
CORS_ORIGINS=*
LOG_LEVEL=INFO
```

**Frontend `.env.production`**:
```env
VITE_BACKEND_URL=https://lumina-backend-xxxx-uc.a.run.app
```

### 5. Create Terraform Variables File

```bash
cd backend/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
project_id              = "lumina-YYYY"
region                  = "us-central1"
environment             = "dev"
storage_bucket_name     = "lumina-assets-lumina-YYYY"  # Must be globally unique
alert_email             = "your-email@example.com"

# Optional API keys (can also use Secret Manager directly)
# gemini_api_key        = "AIza..."
# elevenlabs_api_key    = "..."

# Resource sizing (adjust based on needs)
backend_cpu             = 1
backend_memory          = "512Mi"
backend_min_instances   = 0
backend_max_instances   = 10
frontend_cpu            = 1
frontend_memory         = "256Mi"
frontend_min_instances  = 1
frontend_max_instances  = 10
```

---

## Build Docker Images

### 1. Build Backend Image

```bash
cd ../..  # Back to project root

# Build backend
docker build \
  --build-arg PYTHON_VERSION=3.12 \
  -t gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest \
  -f backend/Dockerfile .

# Verify image
docker images | grep lumina-backend
```

### 2. Build Frontend Image

```bash
# Build frontend
docker build \
  -t gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest \
  -f frontend/Dockerfile .

# Verify image
docker images | grep lumina-frontend
```

### 3. Test Images Locally (Optional)

```bash
# Backend
docker run -p 8080:8080 \
  -e PROJECT_ID=$GOOGLE_PROJECT_ID \
  -e REDIS_HOST=localhost \
  gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest

# Frontend (in another terminal)
docker run -p 3000:80 \
  -e VITE_BACKEND_URL=http://localhost:8080 \
  gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest
```

### 4. Push to Google Container Registry (GCR)

```bash
# Authenticate Docker to GCR
gcloud auth configure-docker

# Push backend
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest

# Push frontend
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest
```

---

## Deploy Infrastructure

### 1. Initialize Terraform

```bash
cd backend/terraform
terraform init
```

Expected output:
```
Initializing the backend...
Initializing provider plugins...
Terraform has been successfully initialized!
```

### 2. Plan Infrastructure

```bash
terraform plan \
  -var="project_id=$GOOGLE_PROJECT_ID" \
  -var="region=us-central1" \
  -var="backend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest" \
  -var="frontend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest" \
  -out=tfplan
```

Review the plan carefully. It should show:
- 15+ resources to create
- Cloud Run services (backend + frontend)
- Firestore database
- Redis instance
- Pub/Sub topics and subscriptions
- Cloud Storage bucket
- Service accounts and IAM bindings
- KMS key ring
- Monitoring alerts (if email configured)

### 3. Apply Infrastructure

```bash
terraform apply tfplan
```

This takes 10-15 minutes. Terraform outputs when complete:

```
Apply complete! Resources: 25 added, 0 changed, 0 destroyed.

Outputs:

backend_service_url = "https://lumina-backend-xxxx-uc.a.run.app"
frontend_service_url = "https://lumina-frontend-xxxx-uc.a.run.app"
redis_host = "10.0.0.3"
redis_port = 6379
storage_bucket_name = "lumina-assets-xxxx"
```

**Save these URLs!** You'll need them for configuration.

---

## Post-Deployment Configuration

### 1. Configure Frontend Environment

Update `frontend/.env.production` with the deployed backend URL:

```env
VITE_BACKEND_URL=https://lumina-backend-xxxx-uc.a.run.app
```

### 2. Rebuild and Push Frontend

```bash
cd ../..
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest -f frontend/Dockerfile .
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest
```

### 3. Trigger Backend Redeployment (Optional)

If you need to update backend:

```bash
# Push new image
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest -f backend/Dockerfile .
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest

# Terraform will auto-deploy on next apply if image tag changed
cd backend/terraform
terraform apply tfplan
```

### 4. Set Up Custom Domain (Optional)

```bash
# Map custom domain to Cloud Run service
gcloud run domain-mappings add \
  --service=lumina-frontend-xxxx \
  --domain=yourdomain.com

# Verify domain ownership and configure DNS
```

---

## Verification

### 1. Health Checks

```bash
# Backend health
curl https://lumina-backend-xxxx-uc.a.run.app/healthz

# Expected: {"status":"healthy"}
```

```bash
# Frontend health
curl -I https://lumina-frontend-xxxx-uc.a.run.app

# Expected: HTTP/2 200
```

### 2. WebSocket Connection Test

Open browser console on frontend URL:

```javascript
// Test WebSocket connection
const ws = new WebSocket('wss://lumina-backend-xxxx-uc.a.run.app/ws/presence/test-session');
ws.onopen = () => console.log('✅ WebSocket connected');
ws.onerror = (e) => console.error('❌ WebSocket error', e);
ws.onclose = () => console.log('WebSocket closed');
```

### 3. Redis Connection

```bash
# Connect to Redis instance
gcloud redis instances describe lumina-redis-xxxx --region us-central1

# Check connection info
gcloud redis instances describe lumina-redis-xxxx --region us-central1 \
  --format="value(host,port)"
```

### 4. Firestore Data

1. Go to GCP Console → Firestore
2. Verify database is in `(default)` collection
3. Test write operation via API

### 5. Pub/Sub Topics

```bash
gcloud pubsub topics list --filter="name:lumina"
# Should show: presence-events, chronicle-events, conductor-actions, session-updates
```

### 6. Cloud Storage Bucket

```bash
gsutil ls -l gs://lumina-assets-xxxx/
# Should show empty bucket (or uploaded assets)
```

### 7. Monitoring Alerts

1. Go to GCP Console → Monitoring → Alerting
2. Verify alert policies created
3. Check notification channel (email) is verified

### 8. Run Automated Verification Script

```bash
cd backend/scripts
chmod +x verify-deployment.sh

./verify-deployment.sh \
  --backend-url=https://lumina-backend-xxxx-uc.a.run.app \
  --frontend-url=https://lumina-frontend-xxxx-uc.a.run.app \
  --redis-host=10.0.0.3 \
  --redis-port=6379
```

---

## Troubleshooting

### Cloud Run Deployment Fails

**Check logs:**
```bash
gcloud run services logs tail lumina-backend-xxxx --region us-central1
gcloud builds list --limit=10
gcloud builds log <BUILD_ID>
```

**Common issues:**
- **Image not found**: Ensure image is pushed to GCR and tag is correct
- **Service account permissions**: Check IAM bindings
- **Memory/CPU limits**: Adjust in variables.tf
- **Startup probe failing**: Check `/healthz` endpoint returns 200 within 10s

### Redis Connection Refused

**Check Redis status:**
```bash
gcloud redis instances describe lumina-redis-xxxx --region us-central1
```

**Verify VPC access:**
- Cloud Run must have VPC connector (create if needed)
- Redis authorized network includes Cloud Run service

**Test connection from Cloud Run:**
```bash
gcloud run services logs tail lumina-backend-xxxx --region us-central1 | grep -i redis
```

### Firestore Permission Denied

**Check service account roles:**
```bash
gcloud projects get-iam-policy $GOOGLE_PROJECT_ID \
  --flatten="bindings[].members" \
  --format='table(bindings.role)' \
  --filter="bindings.members:serviceAccount:lumina-backend-sa@$GOOGLE_PROJECT_ID.iam.gserviceaccount.com"
```

Should include `roles/firestore.user`. If missing:
```bash
gcloud projects add-iam-policy-binding $GOOGLE_PROJECT_ID \
  --member="serviceAccount:lumina-backend-sa@$GOOGLE_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/firestore.user"
```

### Pub/Sub Not Receiving Messages

**Check subscription:**
```bash
gcloud pubsub subscriptions pull lumina-presence-subscription --limit=10 --auto-ack
```

**Verify topic exists:**
```bash
gcloud pubsub topics describe presence-events
```

**Check IAM:**
```bash
gcloud pubsub subscriptions get-iam-policy lumina-presence-subscription
```

### 502 Bad Gateway on Cloud Run

**Causes:**
- Container crashed on startup
- Health check failing
- Request timeout

**Diagnose:**
```bash
gcloud run services logs tail lumina-backend-xxxx --region us-central1
gcloud run services describe lumina-backend-xxxx --region us-central1
```

**Fix:**
- Check container logs for exceptions
- Verify all environment variables set
- Ensure `/healthz` endpoint returns 200 quickly
- Increase timeout in Terraform if needed (default 300s)

### CORS Errors

Update backend CORS configuration in `app/main.py` or via environment variable:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Redeploy backend after changes.

---

## Production Hardening

### 1. Enable VPC Connector (for Redis private access)

```bash
# Create VPC connector
gcloud compute networks vpc-access connectors create lumina-connector \
  --network=default \
  --region=us-central1 \
  --range=10.8.0.0/28

# Update Terraform variables
backend_terraform/variables.tf:
  vpc_connector = "lumina-connector"

# Update Cloud Run service in main.tf:
  template {
    spec {
      containers { ... }
      vpc_access {
        connector = "lumina-connector"
        egress = "ALL_TRAFFIC"
      }
    }
  }
```

### 2. Set Minimum Instances for Warm Containers

```hcl
backend_min_instances = 2  # Prevent cold starts
frontend_min_instances = 1
```

### 3. Enable Cloud CDN for Frontend

```bash
gcloud compute url-maps add-path-matcher lumina-cdn \
  --default-service=lumina-frontend-xxxx-uc.a.run.app
```

### 4. Configure Cloud Armor (DDoS Protection)

```bash
gcloud compute security-policies create lumina-policy
gcloud compute security-policies rules create 1000 \
  --security-policy=lumina-policy \
  --action=allow \
  --description="Allow all traffic"
```

### 5. Set Up Budget Alerts

```bash
gcloud billing budgets create \
  --billing-account=XXXXXX \
  --display-name="LUMINA Budget" \
  --budget-amount=100 \
  --threshold-rule=percent=0.5,spend_basis=CURRENT_SPEND \
  --threshold-rule=percent=0.8,spend_basis=CURRENT_SPEND \
  --threshold-rule=percent=0.9,spend_basis=CURRENT_SPEND \
  --notification-channel=your-email@example.com
```

### 6. Enable Cloud Trace and Profiler

Already enabled via IAM roles. View traces:
- GCP Console → Cloud Trace
- GCP Console → Cloud Profiler

### 7. Backup Firestore

```bash
# Export Firestore to Cloud Storage
gcloud firestore export gs://lumina-assets-xxxx/firestore-backup-$(date +%Y%m%d)

# Schedule daily exports via Cloud Scheduler
gcloud scheduler jobs create http firestore-backup \
  --schedule="0 2 * * *" \
  --uri="https://firestore.googleapis.com/v1/projects/$GOOGLE_PROJECT_ID/databases/(default):exportDocuments?outputUriPrefix=gs://lumina-assets-xxxx/firestore-backups" \
  --http-method=POST \
  --headers="Authorization=Bearer $(gcloud auth print-access-token)"
```

---

## Monitoring

### Key Metrics to Monitor

| Metric | Threshold | Alert |
|--------|-----------|-------|
| Backend latency P95 | > 1000ms | Warning |
| Backend error rate | > 5% | Critical |
| Frontend latency P95 | > 500ms | Warning |
| Redis memory usage | > 80% | Warning |
| Firestore write latency | > 100ms | Warning |
| Cloud Run instance count | > 80% max | Warning |

### Viewing Logs

```bash
# All services
gcloud logging read "resource.type=cloud_run_revision" --limit=50

# Backend only
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=lumina-backend-xxxx" --limit=100

# Error logs
gcloud logging read "severity>=ERROR" --limit=50
```

### Creating Dashboard

1. GCP Console → Monitoring → Dashboards → Create Dashboard
2. Add charts for:
   - Cloud Run request count and latency
   - Redis memory usage and connections
   - Firestore operation counts
   - Pub/Sub message backlog
   - Error rates

---

## Updating Deployment

### Rolling Update

```bash
# Build and push new image
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest .
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest

# Update Cloud Run (traffic shift)
gcloud run services update-traffic lumina-backend-xxxx \
  --region us-central1 \
  --to-revisions=lumina-backend-xxxx-00001-abc=100
```

### Blue-Green Deployment

```bash
# Deploy new revision with different tag
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:v2 .
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:v2

# Update Terraform to use new image
terraform apply -var="backend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:v2"

# After verification, switch traffic
gcloud run services update-traffic lumina-backend-xxxx \
  --region us-central1 \
  --to-revisions=lumina-backend-xxxx-00002-def=100
```

---

## Cost Optimization

### 1. Scale to Zero (Dev/Staging)

```hcl
backend_min_instances = 0
frontend_min_instances = 0
```

### 2. Use Smaller Instance Sizes

```hcl
backend_cpu = 1
backend_memory = "512Mi"  # Minimum for Cloud Run is 512Mi
frontend_cpu = 1
frontend_memory = "256Mi"
```

### 3. Set Redis to Basic Tier (Dev)

```hcl
redis_tier = "BASIC"
redis_memory_size_gb = 1  # Minimum
```

### 4. Enable Storage Lifecycle

Already configured in `main.tf`: deletes objects older than 30 days (adjust as needed).

### 5. Set Pub/Sub Retention to Minimum

```hcl
message_retention_duration = "60s"  # Default is 600s
```

---

## Security Checklist

- [ ] Service accounts have least-privilege roles
- [ ] No hardcoded secrets in code or Docker images
- [ ] Cloud Storage bucket encrypted with KMS
- [ ] Redis is not publicly accessible
- [ ] Cloud Run services have VPC connector (for private resources)
- [ ] Secret Manager used for API keys
- [ ] CORS configured appropriately (not wildcard in prod)
- [ ] Cloud Armor enabled for DDoS protection
- [ ] Binary Authorization enforced (optional)
- [ ] Container scanning enabled in Cloud Build

---

## Rollback

### Rollback Cloud Run

```bash
# List revisions
gcloud run services describe lumina-backend-xxxx --region us-central1 \
  --format="value(status.traffic)"

# Rollback to previous revision
gcloud run services update-traffic lumina-backend-xxxx \
  --region us-central1 \
  --to-revisions=lumina-backend-xxxx-00000-xyz=100
```

### Rollback Terraform

```bash
terraform apply -var="backend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:previous-tag"
```

### Destroy All Resources

```bash
terraform destroy
```

**Warning**: This deletes all data. Backup Firestore and Cloud Storage first!

---

## Support Resources

- **GCP Console**: https://console.cloud.google.com
- **Cloud Run Docs**: https://cloud.google.com/run/docs
- **Terraform GCP Provider**: https://registry.terraform.io/providers/hashicorp/google/latest/docs
- **Firestore Docs**: https://cloud.google.com/firestore/docs
- **Redis Memorystore**: https://cloud.google.com/memorystore/docs/redis/

---

## Next Steps After Deployment

1. ✅ Run verification script (`scripts/verify-deployment.sh`)
2. ✅ Test full user flow in browser
3. ✅ Set up monitoring dashboards
4. ✅ Configure budget alerts
5. ✅ Test disaster recovery (backup/restore)
6. ✅ Prepare demo video showcasing all three souls
7. ✅ Complete Devpost submission
8. ✅ Schedule team review and final polish

---

**Deployment Complete!** 🎉

Your LUMINA system is now running on Google Cloud Platform with:
- ✅ Serverless auto-scaling backend and frontend
- ✅ Real-time WebSocket communication
- ✅ Persistent session storage (Firestore + Redis)
- ✅ Secure API key management (Secret Manager)
- ✅ Production-grade monitoring and alerts
- ✅ Cost-optimized resource allocation

Enjoy your sovereign multi-soul AI agent system!
