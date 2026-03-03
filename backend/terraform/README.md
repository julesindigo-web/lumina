# LUMINA Terraform Infrastructure

This directory contains Terraform configuration for deploying LUMINA to Google Cloud Platform.

## Architecture Overview

LUMINA uses the following GCP services:

- **Cloud Run**: Serverless container hosting for backend (FastAPI) and frontend (React)
- **Firestore**: NoSQL database for session persistence and conversation history
- **Redis (Memorystore)**: In-memory cache for real-time session state with TTL
- **Cloud Pub/Sub**: Message queue for inter-soul communication
- **Cloud Storage**: Object storage for generated images, audio, and video assets
- **Secret Manager**: Secure storage for API keys (Gemini, ElevenLabs)
- **Cloud Monitoring**: Alerts and metrics for production monitoring

## Prerequisites

1. **GCP Account** with billing enabled
2. **gcloud CLI** installed and authenticated
3. **Terraform** >= 1.5.0 installed
4. **Docker** installed and configured
5. **Project ID**: Create or use existing GCP project

## Quick Start

### 1. Set Environment Variables

```bash
export GOOGLE_PROJECT_ID="your-project-id"
export GOOGLE_REGION="us-central1"
export GEMINI_API_KEY="your-gemini-api-key"  # Optional if using service account
export ELEVENLABS_API_KEY="your-elevenlabs-key"
```

### 2. Create Terraform Variables File

```bash
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` with your values:

```hcl
project_id              = "your-project-id"
region                  = "us-central1"
environment             = "dev"
storage_bucket_name     = "lumina-assets-YYYY"  # Must be globally unique
alert_email             = "your-email@example.com"
gemini_api_key          = ""  # Optional: leave empty to use Secret Manager
elevenlabs_api_key      = ""  # Optional: leave empty to use Secret Manager
```

### 3. Build and Push Docker Images

```bash
# Build backend
cd ../..
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest -f backend/Dockerfile .

# Build frontend
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest -f frontend/Dockerfile .

# Push to Artifact Registry
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest
```

### 4. Initialize and Apply Terraform

```bash
cd terraform

# Initialize Terraform
terraform init

# Plan infrastructure
terraform plan -var="project_id=$GOOGLE_PROJECT_ID" \
                -var="region=$GOOGLE_REGION" \
                -var="backend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest" \
                -var="frontend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest"

# Apply infrastructure
terraform apply -var="project_id=$GOOGLE_PROJECT_ID" \
                -var="region=$GOOGLE_REGION" \
                -var="backend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-backend:latest" \
                -var="frontend_image=gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest"
```

### 5. Wait for Deployment

Terraform will output the service URLs when complete:

```bash
Outputs:

frontend_service_url = "https://lumina-frontend-xxxx-uc.a.run.app"
backend_service_url  = "https://lumina-backend-xxxx-uc.a.run.app"
redis_host           = "10.0.0.3"
redis_port           = 6379
storage_bucket_name  = "lumina-assets-xxxx"
```

### 6. Configure Frontend

Update `frontend/.env.production` with the backend URL:

```env
VITE_BACKEND_URL=https://lumina-backend-xxxx-uc.a.run.app
```

Rebuild and push frontend:

```bash
cd ../..
docker build -t gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest -f frontend/Dockerfile .
docker push gcr.io/$GOOGLE_PROJECT_ID/lumina-frontend:latest
```

## Resource Estimates (Dev Environment)

| Resource | Specification | Monthly Cost (USD) |
|-----------|---------------|-------------------|
| Cloud Run Backend | 1 vCPU, 512MiB, 100 req/s | ~$25-35 |
| Cloud Run Frontend | 1 vCPU, 256MiB, 50 req/s | ~$15-25 |
| Redis (Basic) | 1 GB, Basic tier | ~$15-20 |
| Firestore | ~10 GB storage, 50K reads/writes | ~$5-10 |
| Pub/Sub | ~1M messages/month | ~$2-5 |
| Cloud Storage | ~10 GB storage, ~50 GB egress | ~$2-5 |
| **Total** | | **~$64-105/month** |

Production costs scale with usage. See [GCP Pricing Calculator](https://cloud.google.com/products/calculator).

## Configuration

### Customizing Resources

Edit `variables.tf` or pass via command line:

```bash
terraform apply \
  -var="backend_cpu=2" \
  -var="backend_memory=1024Mi" \
  -var="backend_min_instances=1" \
  -var="backend_max_instances=20"
```

### Environment-Specific Configurations

Create `environments/dev/variables.tf` and `environments/prod/variables.tf` for different settings:

```hcl
variable "backend_min_instances" {
  default = 0  # Dev: scale to zero
}

variable "backend_min_instances" {
  default = 2  # Prod: always warm
}
```

## Monitoring and Alerts

- **Cloud Monitoring Dashboard**: Auto-created with latency and error rate metrics
- **Alert Email**: Configured via `alert_email` variable
- **Logs**: View in Cloud Logging with resource type "Cloud Run Revision"
- **Error Reporting**: Automatic error aggregation in GCP Console

## Troubleshooting

### Terraform State Issues

```bash
# Refresh state
terraform refresh

# Import existing resource
terraform import google_cloud_run_service.backend projects/{{project}}/regions/{{region}}/services/lumina-backend-xxxx
```

### Cloud Run Deployment Failures

```bash
# Check Cloud Run logs
gcloud run services logs tail lumina-backend-xxxx --region us-central1

# Check Cloud Build logs
gcloud builds list --filter="source:cloudsource" --limit 10
```

### Redis Connection Issues

Ensure Redis is in the same region as Cloud Run services. Check VPC configuration:

```bash
gcloud redis instances describe lumina-redis-xxxx --region us-central1
```

### Firestore Not Accessible

Verify service account has `roles/firestore.user` role:

```bash
gcloud projects get-iam-policy $GOOGLE_PROJECT_ID \
  --flatten="bindings[].members" \
  --format='table(bindings.role)' \
  --filter="bindings.members:serviceAccount:lumina-backend-sa@$GOOGLE_PROJECT_ID.iam.gserviceaccount.com"
```

## Security Considerations

1. **Service Accounts**: Least-privilege IAM roles configured
2. **Secrets**: API keys stored in Secret Manager, not environment variables
3. **Network**: Cloud Run services can be restricted to internal traffic only
4. **Encryption**: Cloud Storage bucket encrypted with KMS
5. **VPC**: Redis deployed in VPC, Cloud Run can connect via VPC connector

## Production Hardening

1. **Enable VPC Connector** for Cloud Run to access Redis privately
2. **Configure Cloud Armor** for DDoS protection
3. **Set up Cloud CDN** for frontend static assets
4. **Enable Cloud Trace** for distributed tracing
5. **Configure budget alerts** in GCP Billing
6. **Set up backup/restore** for Firestore (managed export/import)
7. **Implement CI/CD** with proper approval gates
8. **Use separate GCP projects** for dev/staging/prod

## Cost Optimization

1. **Set min_instances=0** for non-production to scale to zero
2. **Use Preemptible VMs** for Redis (if using STANDARD_HA tier)
3. **Enable Cloud Storage lifecycle** to delete old assets automatically
4. **Set Pub/Sub retention** to minimum required (default 600s)
5. **Monitor with Budgets** and set alerts at 50%, 80%, 90% of budget

## Maintenance

### Updating Infrastructure

```bash
terraform plan -out=tfplan
terraform apply tfplan
```

### Destroying Infrastructure

```bash
terraform destroy
```

**Warning**: This will delete all data in Firestore and Cloud Storage. Backup first!

## Support

For issues, check:
- Terraform state: `terraform state list`
- GCP Console: Cloud Run, Firestore, Redis dashboards
- Cloud Logging: Filter by resource type
- GitHub Issues: https://github.com/your-repo/issues
