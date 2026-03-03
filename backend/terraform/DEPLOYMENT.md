# Lumina Deployment Guide

This guide covers deploying Lumina to Google Cloud Platform using Terraform.

## Pre-Deployment Checklist

### 1. GCP Project Setup

- [ ] Create GCP project at https://console.cloud.google.com/
- [ ] Enable billing
- [ ] Note your Project ID (e.g., `lumina-123456`)
- [ ] Install and initialize gcloud CLI: https://cloud.google.com/sdk/docs/install

### 2. Service Account Creation

Create a service account for Terraform with necessary permissions:

```bash
# Create service account
gcloud iam service-accounts create terraform-admin \
  --display-name="Terraform Admin" \
  --description="Service account for Terraform deployments"

# Grant roles
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:terraform-admin@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/editor"

# Create and download key
gcloud iam service-accounts keys create terraform-key.json \
  --iam-account=terraform-admin@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

### 3. API Keys

Obtain API keys:

- **Gemini API**: Get from Google AI Studio https://aistudio.google.com/
- **ElevenLabs API**: Get from https://elevenlabs.io/

Store them in Secret Manager (recommended) or keep ready for terraform.tfvars.

### 4. Clone and Setup

```bash
git clone <your-repo>
cd lumina
```

## Deployment Steps

### Step 1: Configure Terraform Variables

```bash
cd backend/terraform

# Copy example config
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values
# Minimum required:
#   project_id = "your-gcp-project-id"
#   gemini_api_key = "your-gemini-key"  # optional if using Secret Manager
#   elevenlabs_api_key = "your-elevenlabs-key"  # optional if using Secret Manager
```

### Step 2: Initialize Terraform

```bash
terraform init
```

This downloads providers and initializes the working directory.

### Step 3: Plan Infrastructure

```bash
terraform plan -var="project_id=your-project-id"
```

Review the output carefully. It should show ~40 resources to create.

### Step 4: Apply Infrastructure

```bash
terraform apply -var="project_id=your-project-id"
```

Type `yes` when prompted. This takes 10-15 minutes.

### Step 5: Build and Push Docker Images

After Terraform completes, you'll have service URLs. Now deploy your code:

```bash
# From project root
cd ..

# Authenticate Docker to GCR
gcloud auth configure-docker

# Build and push backend
docker build -t gcr.io/YOUR_PROJECT_ID/lumina-backend:latest -f backend/Dockerfile .
docker push gcr.io/YOUR_PROJECT_ID/lumina-backend:latest

# Build and push frontend
docker build -t gcr.io/YOUR_PROJECT_ID/lumina-frontend:latest -f frontend/Dockerfile .
docker push gcr.io/YOUR_PROJECT_ID/lumina-frontend:latest
```

### Step 6: Verify Deployment

```bash
# Get service URLs from Terraform outputs
cd backend/terraform
terraform output frontend_service_url
terraform output backend_service_url
```

Open the frontend URL in your browser. You should see the Lumina interface.

### Step 7: Test WebSocket Connection

Open browser DevTools > Console and check for WebSocket connection. You should see:

```
WebSocket connected to wss://lumina-backend-xxxx.a.run.app/ws/presence/SESSION_ID
```

## Using GitHub Actions (CI/CD)

### Setup Secrets

In your GitHub repository, add these secrets:

- `GCP_PROJECT_ID`: Your GCP project ID
- `GCP_SA_KEY`: The JSON key file content for the Terraform service account
- `GEMINI_API_KEY`: Your Gemini API key (optional, can use Secret Manager)
- `ELEVENLABS_API_KEY`: Your ElevenLabs API key (optional)

### Trigger Deployment

Push to `main` branch triggers automatic:

1. Backend tests (pytest, mypy, black)
2. Frontend tests (vitest, tsc, eslint)
3. Security scan (Trivy)
4. Docker image build and push
5. Terraform apply
6. Smoke tests
7. GitHub Deployment status

## Post-Deployment

### 1. Verify Services

```bash
# Check Cloud Run services
gcloud run services list --region us-central1

# Check Redis
gcloud redis instances describe lumina-redis --region us-central1

# Check Firestore
gcloud firestore databases list
```

### 2. View Logs

```bash
# Backend logs
gcloud logs tail -s lumina-backend --region us-central1

# Frontend logs
gcloud logs tail -s lumina-frontend --region us-central1
```

### 3. Test Pub/Sub

```bash
# List topics
gcloud pubsub topics list

# Publish test message
gcloud pubsub topics publish presence-events --message='{"test": true}'
```

### 4. Monitor

- Cloud Monitoring dashboard: https://console.cloud.google.com/monitoring
- Cloud Logging: https://console.cloud.google.com/logs
- Error Reporting: https://console.cloud.google.com/errors

## Troubleshooting

### Terraform fails with permission errors

Ensure your service account has `roles/editor` or at least:
- `roles/run.admin`
- `roles/redis.admin`
- `roles/firestore.admin`
- `roles/pubsub.admin`
- `roles/storage.admin`
- `roles/secretmanager.admin`

### Redis connection timeout

Redis takes 5-10 minutes to provision. Wait and retry.

Check Redis status:
```bash
gcloud redis instances describe lumina-redis --region us-central1
```

Ensure backend has `roles/redis.viewer` and VPC connector is set (if using private Redis).

### Cloud Run deployment fails

Check build logs:
```bash
gcloud builds list
gcloud builds log BUILD_ID
```

Common issues:
- Container doesn't listen on port 8080 (FastAPI default)
- Health check endpoint `/healthz` returns non-200
- Missing dependencies in Dockerfile

### WebSocket connection refused

1. Check backend URL in frontend `.env` or config
2. Verify backend service allows unauthenticated invoker:
   ```bash
   gcloud run services add-iam-policy-binding lumina-backend \
     --member="allUsers" \
     --role="roles/run.invoker" \
     --region us-central1
   ```
3. Check CORS configuration in backend
4. Verify WebSocket endpoint path: `/ws/presence/{session_id}`

### Pub/Sub push subscription failing

Push subscriptions require the backend to be publicly accessible and the service account to have `run.invoker`:

```bash
gcloud run services add-iam-policy-binding lumina-backend \
  --member="serviceAccount:lumina-backend-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/run.invoker" \
  --region us-central1
```

### 502 Bad Gateway from Cloud Run

Service is still starting or crashed. Check logs:

```bash
gcloud logs tail -s lumina-backend --region us-central1
```

Common causes:
- Container startup error (check Dockerfile CMD)
- Out of memory (increase memory limit)
- Health check failing (ensure `/healthz` returns 200 quickly)

### Frontend can't connect to backend

Check `BACKEND_URL` environment variable in frontend service:

```bash
gcloud run services describe lumina-frontend --region us-central1 \
  --format="value(spec.template.spec.containers[0].env)"
```

Update if needed and redeploy.

## Scaling and Performance

### Adjust Backend Scaling

Edit `backend/terraform/variables.tf`:

```hcl
variable "min_instances" {
  default = 2  # Increase for always-warm WebSocket
}

variable "max_instances" {
  default = 20  # Increase for higher load
}

variable "concurrency" {
  default = 100  # Increase for more connections per instance
}
```

Then `terraform apply`.

### Redis Performance

For production, upgrade Redis:

```hcl
redis_tier = "STANDARD_HA"  # High availability
redis_memory_size_gb = 4     # More memory
```

### Monitoring Alerts

Alerts are created if `enable_monitoring = true`. View them:

```bash
gcloud monitoring policies list
```

Adjust thresholds in `backend/terraform/main.tf` if needed.

## Cost Optimization

### Use Preemptible VMs (Not recommended for WebSocket)

Cloud Run doesn't support preemptible, but you can set min_instances=0 for non-critical services.

### Set Up Budget Alerts

```bash
gcloud billing budgets create \
  --billing-account=YOUR_BILLING_ACCOUNT \
  --display-name="Lumina Budget" \
  --budget-amount=100 \
  --threshold-rule=percent=0.5
```

### Clean Up Unused Resources

```bash
# Delete old Firestore documents (set TTL)
# Clean up old storage objects
gsutil ls gs://YOUR_BUCKET/** | gsutil -m rm

# Terraform destroy when not in use
terraform destroy
```

## Production Hardening

### 1. Custom Domain

```bash
# Map domain to Cloud Run
gcloud run domain-mappings create \
  --service=lumina-frontend \
  --domain=yourdomain.com \
  --region=us-central1
```

### 2. SSL Certificates

Cloud Run automatically provisions SSL for custom domains.

### 3. VPC Connector (for private Redis)

```bash
# Create VPC connector
gcloud compute networks vpc-access connectors create lumina-connector \
  --network default \
  --region us-central1 \
  --range 10.8.0.0/28

# Update Terraform variables
variable "vpc_connector" {
  default = "projects/YOUR_PROJECT/locations/us-central1/connectors/lumina-connector"
}
```

Then update backend Cloud Run annotation in `main.tf`:
```hcl
"run.googleapis.com/vpc-access-connector" = var.vpc_connector
```

### 4. Cloud Armor (DDoS Protection)

Create security policy and apply to Cloud Run services.

### 5. Secret Rotation

Set up Cloud Scheduler to rotate API keys periodically and update Secret Manager.

## Backup and Disaster Recovery

### Firestore Export

```bash
gcloud firestore export gs://YOUR_BUCKET/firestore-backup-$(date +%Y%m%d)
```

### Redis RDB Backup

Redis Memorystore automatically creates backups. To restore, create new instance from backup.

### Terraform State

Store Terraform state in remote backend (recommended):

```hcl
terraform {
  backend "gcs" {
    bucket = "lumina-terraform-state"
    prefix = "terraform/state"
  }
}
```

## Support

For issues:
1. Check GCP Console for resource status
2. Review Cloud Logging
3. Run `terraform validate` and `terraform plan`
4. Consult Terraform Google Provider docs
