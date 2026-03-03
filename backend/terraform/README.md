# Lumina GCP Infrastructure Terraform Configuration

This directory contains Terraform configuration for deploying the Lumina multi-soul AI agent system to Google Cloud Platform.

## Architecture Overview

Lumina consists of:

- **Backend**: FastAPI WebSocket server running on Cloud Run
- **Frontend**: React SPA running on Cloud Run
- **Redis**: Memorystore for real-time session state
- **Firestore**: NoSQL database for persistent session storage
- **Pub/Sub**: Message queue for inter-soul communication
- **Cloud Storage**: Asset storage for generated images/audio/video
- **Secret Manager**: API key management for Gemini and ElevenLabs
- **Cloud Scheduler**: Automated session cleanup
- **Cloud Monitoring**: Alerts and dashboards

## Prerequisites

1. **GCP Account**: Create a project at https://console.cloud.google.com/
2. **Billing**: Enable billing for your project
3. **Terraform**: Install Terraform >= 1.5.0
4. **gcloud**: Install and initialize Google Cloud SDK
5. **API Keys**: Obtain Gemini API key and ElevenLabs API key

## Quick Start

### 1. Configure Variables

Copy the example tfvars file and fill in your values:

```bash
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` with your configuration:

```hcl
project_id     = "your-gcp-project-id"
region         = "us-central1"
gemini_api_key = "your-gemini-api-key"  # Or use Secret Manager directly
```

### 2. Initialize Terraform

```bash
cd backend/terraform
terraform init
```

### 3. Plan Infrastructure

```bash
terraform plan -var="project_id=your-project-id"
```

Review the plan carefully to understand what resources will be created.

### 4. Apply Infrastructure

```bash
terraform apply -var="project_id=your-project-id"
```

This will create all GCP resources. It may take 10-15 minutes.

### 5. Deploy Application Code

After infrastructure is created, deploy your code:

```bash
# Build and push backend
cd ../..
docker build -t gcr.io/YOUR_PROJECT_ID/lumina-backend:latest -f backend/Dockerfile .
docker push gcr.io/YOUR_PROJECT_ID/lumina-backend:latest

# Build and push frontend
docker build -t gcr.io/YOUR_PROJECT_ID/lumina-frontend:latest -f frontend/Dockerfile .
docker push gcr.io/YOUR_PROJECT_ID/lumina-frontend:latest
```

Or use Cloud Build:

```bash
gcloud builds submit --config=cloudbuild.yaml .
```

### 6. Access the Application

After deployment, Terraform will output the service URLs:

```
frontend_service_url = "https://lumina-frontend-xxxxxx-uc.a.run.app"
backend_service_url  = "https://lumina-backend-xxxxxx-uc.a.run.app"
```

Open the frontend URL in your browser to use Lumina.

## Configuration Details

### Environment Variables

The backend Cloud Run service automatically receives these environment variables from Terraform:

- `PROJECT_ID`: GCP project ID
- `REGION`: GCP region
- `ENVIRONMENT`: dev/staging/prod
- `REDIS_HOST`: Redis instance hostname
- `REDIS_PORT`: Redis port (6379)
- `FIRESTORE_DATABASE`: Firestore database name
- `STORAGE_BUCKET`: Cloud Storage bucket name
- `PUBSUB_TOPICS`: Comma-separated list of Pub/Sub topics
- `GEMINI_API_KEY`: Retrieved from Secret Manager
- `ELEVENLABS_API_KEY`: Retrieved from Secret Manager

### Service Accounts

Two service accounts are created with least-privilege IAM roles:

- **Backend SA** (`lumina-backend-sa`): Full access to required GCP services
- **Frontend SA** (`lumina-frontend-sa`): Read-only access to storage

### Networking

- All services are publicly accessible via HTTPS
- Redis is only accessible from Cloud Run via internal network
- VPC connector is configured for private Redis access
- CORS is configured for development; restrict in production

### Scaling

Backend Cloud Run configuration:

- **Min instances**: 1 (always warm for WebSocket)
- **Max instances**: 10 (auto-scale under load)
- **Concurrency**: 80 WebSocket connections per instance
- **Memory**: 2GB
- **CPU**: 1 vCPU
- **Timeout**: 3600 seconds (1 hour for long WebSocket connections)

Frontend Cloud Run configuration:

- **Min instances**: 1
- **Max instances**: 10
- **Concurrency**: 100
- **Memory**: 512MB

### Monitoring

If `enable_monitoring = true`, the following alerts are created:

- **High WebSocket Latency**: Triggers if latency > 1 second
- **High Error Rate**: Triggers if error rate > 5%

Logs are automatically sent to Cloud Logging. View logs in GCP Console > Logging.

## Development vs Production

### Development (environment = "dev")

- Redis: BASIC tier (single instance, no HA)
- Storage: `force_destroy = true` (auto-delete on terraform destroy)
- Monitoring: Enabled by default
- CORS: Allow all origins (`*`)

### Production (environment = "prod")

Before deploying to production:

1. **Update Redis tier**:
   ```hcl
   redis_tier = "STANDARD_HA"  # High availability
   redis_memory_size_gb = 4     # More memory
   ```

2. **Restrict CORS**:
   ```hcl
   allowed_cors_origins = [
     "https://yourdomain.com",
     "https://www.yourdomain.com"
   ]
   ```

3. **Enable VPC Connector** (optional but recommended):
   ```hcl
   # Add to backend Cloud Run template annotations:
   "run.googleapis.com/vpc-access-connector" = "projects/PROJECT_ID/locations/REGION/connectors/CONNECTOR_NAME"
   ```

4. **Set up custom domain**:
   - Map your domain to Cloud Run service
   - Configure SSL certificates (automatic with Cloud Run)

5. **Review IAM permissions**:
   - Ensure service accounts have only necessary permissions
   - Consider creating custom roles for tighter security

6. **Enable Cloud Armor** (DDoS protection):
   - Create security policies
   - Apply to Cloud Run services

## Managing Secrets

### Option 1: Terraform Variables (Development)

Set API keys directly in `terraform.tfvars`:

```hcl
gemini_api_key = "your-key"
elevenlabs_api_key = "your-key"
```

### Option 2: Secret Manager (Production - Recommended)

Store secrets in GCP Secret Manager and reference them:

```bash
# Create secrets
gcloud secrets create gemini-api-key --replication-policy="automatic"
gcloud secrets versions add gemini-api-key --data-file=-(enter key)

gcloud secrets create elevenlabs-api-key --replication-policy="automatic"
gcloud secrets versions add elevenlabs-api-key --data-file=-
```

Then grant your service account access:

```bash
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:lumina-backend-sa@PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

Terraform will automatically use these secrets.

## Updating Infrastructure

1. Make changes to `.tf` files
2. Run `terraform plan` to preview changes
3. Run `terraform apply` to apply changes

**Important**: Some changes require service replacement (deletion + recreation). Terraform will warn you. Plan maintenance windows accordingly.

## Destroying Infrastructure

To completely remove all resources:

```bash
terraform destroy
```

**Warning**: This will delete all data in Redis, Firestore, and Cloud Storage. Backup important data first.

## Troubleshooting

### Terraform fails to create resources

Check:
- Do you have sufficient IAM permissions? Need `Editor` or `Owner` role
- Is billing enabled on the project?
- Are all required APIs enabled? Terraform will enable them automatically

### Cloud Run deployment fails

Check:
- Is the container image built and pushed to GCR?
- Does the container listen on port 8080?
- Check Cloud Build logs in GCP Console

### Redis connection fails

Check:
- Is Redis instance in `READY` state? (can take 5-10 minutes)
- Is VPC connector configured? (needed for private Redis)
- Are service accounts granted `roles/redis.viewer`?

### WebSocket connections fail

Check:
- Cloud Run timeout is set to 3600 seconds (1 hour)
- Backend service allows unauthenticated invoker (`allUsers`)
- Frontend is connecting to correct backend URL
- Check browser console for CORS errors

### Pub/Sub push subscriptions failing

Check:
- Backend service is deployed and healthy
- Service account has `roles/run.invoker` on backend
- Push endpoint URL is correct
- Check Cloud Run logs for 401/403 errors

## Cost Optimization

- Use `BASIC` Redis tier for development (free tier eligible)
- Set `min_instances = 0` for non-critical services (but WebSocket needs min=1)
- Enable auto-scaling with reasonable `max_instances`
- Set up budget alerts in GCP Billing
- Delete unused resources (old storage objects, old Firestore documents)

## Security Considerations

1. **API Keys**: Never commit to git. Use Secret Manager.
2. **Service Accounts**: Grant minimum permissions needed
3. **CORS**: Restrict to specific origins in production
4. **HTTPS**: All Cloud Run services enforce HTTPS by default
5. **VPC**: Consider VPC connector for private Redis access
6. **Audit Logging**: Enabled by default in GCP
7. **Regular Updates**: Keep Terraform providers updated

## CI/CD Integration

Example GitHub Actions workflow:

```yaml
name: Deploy to GCP

on:
  push:
    branches: [main]

jobs:
  terraform:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: hashicorp/setup-terraform@v2
      - run: terraform init
      - run: terraform plan -var="project_id=${{ secrets.GCP_PROJECT_ID }}"
      - run: terraform apply -auto-approve -var="project_id=${{ secrets.GCP_PROJECT_ID }}"
        env:
          GOOGLE_CREDENTIALS: ${{ secrets.GCP_SA_KEY }}

  deploy:
    needs: terraform
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: |
          gcloud auth configure-docker
          docker build -t gcr.io/${{ secrets.GCP_PROJECT_ID }}/lumina-backend:latest -f backend/Dockerfile .
          docker push gcr.io/${{ secrets.GCP_PROJECT_ID }}/lumina-backend:latest
```

## Support

For issues:
1. Check Terraform state: `terraform state list`
2. Check GCP Console for resource status
3. Review Cloud Logging for error messages
4. Consult Terraform Google Provider docs: https://registry.terraform.io/providers/hashicorp/google/latest/docs

## License

Same as Lumina project license.
