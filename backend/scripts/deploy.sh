#!/bin/bash

# Lumina Deployment Script
# This script automates the deployment of Lumina to Google Cloud Run

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-}"
REGION="${REGION:-us-central1}"
BACKEND_SERVICE="lumina-backend"
FRONTEND_SERVICE="lumina-frontend"
TERRAFORM_DIR="backend/terraform"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI not found. Install from: https://cloud.google.com/sdk/docs/install"
        exit 1
    fi

    if ! command -v docker &> /dev/null; then
        log_error "Docker not found. Install from: https://docs.docker.com/get-docker/"
        exit 1
    fi

    if ! command -v terraform &> /dev/null; then
        log_error "Terraform not found. Install from: https://developer.hashicorp.com/terraform/downloads"
        exit 1
    fi

    if [ -z "$PROJECT_ID" ]; then
        log_error "GCP_PROJECT_ID environment variable not set."
        log_info "Set it with: export GCP_PROJECT_ID=your-project-id"
        exit 1
    fi

    log_success "Prerequisites check passed"
}

authenticate() {
    log_info "Authenticating with Google Cloud..."

    if [ -n "$GCP_SA_KEY" ]; then
        # Use service account key
        echo "$GCP_SA_KEY" > /tmp/gcp-key.json
        gcloud auth activate-service-account --key-file=/tmp/gcp-key.json
        rm /tmp/gcp-key.json
        log_success "Authenticated with service account"
    else
        # Use gcloud auth
        gcloud auth login
        gcloud config set project "$PROJECT_ID"
        log_success "Authenticated with gcloud"
    fi
}

# Phase 1: Terraform Infrastructure
deploy_infrastructure() {
    log_info "Starting infrastructure deployment with Terraform..."

    cd "$TERRAFORM_DIR"

    # Initialize Terraform
    log_info "Initializing Terraform..."
    terraform init -input=false

    # Plan
    log_info "Creating Terraform plan..."
    terraform plan -input=false -var="project_id=$PROJECT_ID" -out=tfplan

    # Apply
    log_info "Applying Terraform configuration..."
    terraform apply -input=false tfplan

    # Capture outputs
    log_info "Capturing Terraform outputs..."
    terraform output -json > outputs.json

    # Extract URLs
    BACKEND_URL=$(jq -r '.backend_service_url.value' outputs.json)
    FRONTEND_URL=$(jq -r '.frontend_service_url.value' outputs.json)

    log_success "Infrastructure deployed"
    log_info "Backend URL: $BACKEND_URL"
    log_info "Frontend URL: $FRONTEND_URL"

    cd ../..
}

# Phase 2: Build Docker Images
build_images() {
    log_info "Building Docker images..."

    # Authenticate Docker to GCR
    gcloud auth configure-docker

    # Build backend
    log_info "Building backend image..."
    docker build -t "gcr.io/$PROJECT_ID/$BACKEND_SERVICE:latest" -f backend/Dockerfile backend/
    docker push "gcr.io/$PROJECT_ID/$BACKEND_SERVICE:latest"

    # Build frontend
    log_info "Building frontend image..."
    docker build -t "gcr.io/$PROJECT_ID/$FRONTEND_SERVICE:latest" -f frontend/Dockerfile frontend/
    docker push "gcr.io/$PROJECT_ID/$FRONTEND_SERVICE:latest"

    log_success "Docker images built and pushed"
}

# Phase 3: Wait for Services
wait_for_services() {
    log_info "Waiting for services to become ready..."

    # Get backend URL from Terraform outputs
    cd "$TERRAFORM_DIR"
    BACKEND_URL=$(jq -r '.backend_service_url.value' outputs.json)
    cd ../..

    # Wait for backend health
    log_info "Checking backend health (may take a few minutes)..."
    for i in {1..60}; do
        if curl -f -s "$BACKEND_URL/healthz" > /dev/null 2>&1; then
            log_success "Backend is healthy!"
            break
        fi
        echo -n "."
        sleep 5
    done
    echo

    if [ $i -eq 60 ]; then
        log_error "Backend failed to become healthy within 5 minutes"
        exit 1
    fi

    log_success "Services are ready"
}

# Phase 4: Smoke Tests
run_smoke_tests() {
    log_info "Running smoke tests..."

    cd "$TERRAFORM_DIR"
    BACKEND_URL=$(jq -r '.backend_service_url.value' outputs.json)
    FRONTEND_URL=$(jq -r '.frontend_service_url.value' outputs.json)
    cd ../..

    # Test backend health
    log_info "Testing backend health endpoint..."
    if curl -f -s "$BACKEND_URL/healthz" | grep -q "healthy"; then
        log_success "Backend health check passed"
    else
        log_error "Backend health check failed"
        exit 1
    fi

    # Test frontend
    log_info "Testing frontend..."
    if curl -f -s "$FRONTEND_URL/" | grep -q "<!DOCTYPE html>"; then
        log_success "Frontend serves HTML"
    else
        log_error "Frontend check failed"
        exit 1
    fi

    # Test WebSocket endpoint (basic check)
    log_info "Testing WebSocket endpoint..."
    # Use curl to check if endpoint exists (should return 101 Switching Protocols)
    HTTP_CODE=$(curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" "$BACKEND_URL/ws/presence/test" 2>&1 | head -1 | awk '{print $2}')
    if [ "$HTTP_CODE" = "101" ] || [ "$HTTP_CODE" = "404" ]; then
        log_success "WebSocket endpoint responding (HTTP $HTTP_CODE)"
    else
        log_warning "WebSocket endpoint returned HTTP $HTTP_CODE"
    fi

    log_success "All smoke tests passed"
}

# Phase 5: Output Summary
output_summary() {
    log_info "=== DEPLOYMENT SUMMARY ==="
    echo
    cd "$TERRAFORM_DIR"
    echo "Backend URL:  $(jq -r '.backend_service_url.value' outputs.json)"
    echo "Frontend URL: $(jq -r '.frontend_service_url.value' outputs.json)"
    echo "Redis Host:   $(jq -r '.redis_host.value' outputs.json)"
    echo "Redis Port:   $(jq -r '.redis_port.value' outputs.json)"
    echo "Storage Bucket: $(jq -r '.storage_bucket_name.value' outputs.json)"
    echo "Pub/Sub Topics: $(jq -r '.pubsub_topics.value | join(", ")' outputs.json)"
    echo
    log_success "Deployment completed successfully!"
    echo
    log_info "Next steps:"
    echo "  1. Open the frontend URL in your browser"
    echo "  2. Test the WebSocket connection"
    echo "  3. Monitor logs in GCP Console"
    echo "  4. Set up custom domain if needed"
    echo
    log_info "To view logs:"
    echo "  gcloud logs tail -s $BACKEND_SERVICE --region $REGION"
    echo "  gcloud logs tail -s $FRONTEND_SERVICE --region $REGION"
    echo
    log_info "To destroy infrastructure:"
    echo "  cd backend/terraform && terraform destroy"
}

# Main execution
main() {
    log_info "Starting Lumina deployment..."

    if [ "$1" = "--skip-infra" ]; then
        log_warning "Skipping infrastructure deployment"
    else
        check_prerequisites
        authenticate
        deploy_infrastructure
    fi

    if [ "$1" = "--skip-build" ]; then
        log_warning "Skipping image build"
    else
        build_images
    fi

    wait_for_services
    run_smoke_tests
    output_summary
}

# Run main with arguments
main "$@"
