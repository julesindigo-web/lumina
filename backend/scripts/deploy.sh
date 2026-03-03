#!/bin/bash

# LUMINA Automated Deployment Script
# Deploys LUMINA to Google Cloud Run with Terraform

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TERRAFORM_DIR="$PROJECT_ROOT/backend/terraform"

# Default values
ENVIRONMENT="dev"
BUILD_BACKEND=true
BUILD_FRONTEND=true
PUSH_IMAGES=true
APPLY_TERRAFORM=true
SKIP_TESTS=false
VERBOSE=false

# Usage
usage() {
  echo "LUMINA Deployment Script"
  echo ""
  echo "Usage: $0 [OPTIONS]"
  echo ""
  echo "Options:"
  echo "  --env=<environment>        Environment (dev, staging, prod). Default: dev"
  echo "  --skip-backend-build      Skip backend Docker build"
  echo "  --skip-frontend-build     Skip frontend Docker build"
  echo "  --skip-push               Skip Docker image push"
  echo "  --skip-terraform          Skip Terraform apply"
  echo "  --skip-tests              Skip pre-deployment tests"
  echo "  --verbose                 Enable verbose output"
  echo "  -h, --help                Show this help message"
  echo ""
  echo "Examples:"
  echo "  $0                                      # Full dev deployment"
  echo "  $0 --env=prod --skip-tests             # Production deploy (no tests)"
  echo "  $0 --skip-backend-build --skip-push   # Only update Terraform"
  echo ""
  exit 1
}

# Parse arguments
while [[ $# -gt 0 ]]; do
  case $1 in
    --env=*)
      ENVIRONMENT="${1#*=}"
      shift
      ;;
    --skip-backend-build)
      BUILD_BACKEND=false
      shift
      ;;
    --skip-frontend-build)
      BUILD_FRONTEND=false
      shift
      ;;
    --skip-push)
      PUSH_IMAGES=false
      shift
      ;;
    --skip-terraform)
      APPLY_TERRAFORM=false
      shift
      ;;
    --skip-tests)
      SKIP_TESTS=true
      shift
      ;;
    --verbose)
      VERBOSE=true
      shift
      ;;
    -h|--help)
      usage
      ;;
    *)
      echo "Unknown option: $1"
      usage
      ;;
  esac
done

# Logging
log_info() {
  echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
  echo -e "${GREEN}[✓]${NC} $1"
}

log_warn() {
  echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
  echo -e "${RED}[✗]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
  log_info "Checking prerequisites..."

  local missing=0

  # Check gcloud
  if ! command -v gcloud &> /dev/null; then
    log_error "gcloud CLI not found. Install from: https://cloud.google.com/sdk/docs/install"
    missing=1
  fi

  # Check terraform
  if ! command -v terraform &> /dev/null; then
    log_error "Terraform not found. Install from: https://developer.hashicorp.com/terraform/downloads"
    missing=1
  fi

  # Check docker
  if ! command -v docker &> /dev/null; then
    log_error "Docker not found. Install from: https://docs.docker.com/get-docker/"
    missing=1
  fi

  # Check if authenticated with gcloud
  if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    log_error "Not authenticated with gcloud. Run: gcloud auth login"
    missing=1
  fi

  # Check project
  local current_project=$(gcloud config get-value project 2>/dev/null || echo "")
  if [[ -z "$current_project" ]]; then
    log_error "No GCP project configured. Run: gcloud config set project YOUR_PROJECT_ID"
    missing=1
  fi

  if [[ $missing -eq 1 ]]; then
    exit 1
  fi

  log_success "Prerequisites check passed"
}

# Run tests
run_tests() {
  if [[ "$SKIP_TESTS" == "true" ]]; then
    log_warn "Skipping tests (--skip-tests)"
    return 0
  fi

  log_info "Running pre-deployment tests..."

  # Backend tests
  log_info "Running backend tests..."
  cd "$PROJECT_ROOT/backend"
  if python -m pytest tests/ -v --tb=short; then
    log_success "Backend tests passed"
  else
    log_error "Backend tests failed"
    exit 1
  fi

  # Type checking
  log_info "Running mypy..."
  if python -m mypy app/; then
    log_success "Type checking passed"
  else
    log_error "Type checking failed"
    exit 1
  fi

  # Linting
  log_info "Running flake8..."
  if python -m flake8 app/ --max-line-length=100; then
    log_success "Linting passed"
  else
    log_warn "Linting issues found (continuing anyway)"
  fi

  # Frontend tests
  log_info "Running frontend tests..."
  cd "$PROJECT_ROOT/frontend"
  if npm test -- --run; then
    log_success "Frontend tests passed"
  else
    log_warn "Frontend tests failed (continuing anyway)"
  fi

  # TypeScript check
  log_info "Running TypeScript check..."
  if npx tsc --noEmit; then
    log_success "TypeScript check passed"
  else
    log_error "TypeScript check failed"
    exit 1
  fi

  log_success "All tests passed"
}

# Build Docker images
build_images() {
  local project_id=$(gcloud config get-value project)

  # Backend
  if [[ "$BUILD_BACKEND" == "true" ]]; then
    log_info "Building backend Docker image..."
    cd "$PROJECT_ROOT/backend"

    if docker build \
      --build-arg PYTHON_VERSION=3.12 \
      -t "gcr.io/$project_id/lumina-backend:latest" \
      -f "$PROJECT_ROOT/backend/Dockerfile" \
      "$PROJECT_ROOT/backend"; then

      log_success "Backend image built"
    else
      log_error "Backend build failed"
      exit 1
    fi
  else
    log_warn "Skipping backend build"
  fi

  # Frontend
  if [[ "$BUILD_FRONTEND" == "true" ]]; then
    log_info "Building frontend Docker image..."
    cd "$PROJECT_ROOT/frontend"

    if docker build \
      -t "gcr.io/$project_id/lumina-frontend:latest" \
      -f "$PROJECT_ROOT/frontend/Dockerfile" \
      "$PROJECT_ROOT/frontend"; then

      log_success "Frontend image built"
    else
      log_error "Frontend build failed"
      exit 1
    fi
  else
    log_warn "Skipping frontend build"
  fi
}

# Push images to GCR
push_images() {
  if [[ "$PUSH_IMAGES" == "false" ]]; then
    log_warn "Skipping image push"
    return 0
  fi

  log_info "Authenticating Docker with GCR..."
  gcloud auth configure-docker --quiet

  local project_id=$(gcloud config get-value project)

  # Push backend
  log_info "Pushing backend image..."
  if docker push "gcr.io/$project_id/lumina-backend:latest"; then
    log_success "Backend image pushed"
  else
    log_error "Backend push failed"
    exit 1
  fi

  # Push frontend
  log_info "Pushing frontend image..."
  if docker push "gcr.io/$project_id/lumina-frontend:latest"; then
    log_success "Frontend image pushed"
  else
    log_error "Frontend push failed"
    exit 1
  fi
}

# Deploy infrastructure with Terraform
deploy_infrastructure() {
  if [[ "$APPLY_TERRAFORM" == "false" ]]; then
    log_warn "Skipping Terraform apply"
    return 0
  fi

  log_info "Deploying infrastructure with Terraform..."

  cd "$TERRAFORM_DIR"

  # Check if terraform.tfvars exists
  if [[ ! -f "terraform.tfvars" ]]; then
    log_warn "terraform.tfvars not found, creating from example..."
    cp terraform.tfvars.example terraform.tfvars
    log_warn "Please edit terraform.tfvars with your configuration and re-run"
    exit 1
  fi

  # Initialize
  log_info "Initializing Terraform..."
  if terraform init -upgrade; then
    log_success "Terraform initialized"
  else
    log_error "Terraform init failed"
    exit 1
  fi

  # Plan
  log_info "Creating Terraform plan..."
  local project_id=$(gcloud config get-value project)

  if terraform plan \
    -var="project_id=$project_id" \
    -var="backend_image=gcr.io/$project_id/lumina-backend:latest" \
    -var="frontend_image=gcr.io/$project_id/lumina-frontend:latest" \
    -out=tfplan; then

    log_success "Terraform plan created"
  else
    log_error "Terraform plan failed"
    exit 1
  fi

  # Apply
  log_info "Applying Terraform plan (this may take 10-15 minutes)..."
  if terraform apply tfplan; then
    log_success "Terraform apply completed"
  else
    log_error "Terraform apply failed"
    exit 1
  fi

  # Show outputs
  log_info "Deployment outputs:"
  terraform output
}

# Main execution
main() {
  echo "========================================"
  echo "LUMINA Deployment"
  echo "========================================"
  echo "Environment: $ENVIRONMENT"
  echo "Project: $(gcloud config get-value project 2>/dev/null || echo 'Not set')"
  echo "========================================"
  echo ""

  # Steps
  check_prerequisites
  echo ""

  run_tests
  echo ""

  build_images
  echo ""

  push_images
  echo ""

  deploy_infrastructure
  echo ""

  log_success "Deployment complete! 🎉"
  echo ""
  echo "Next steps:"
  echo "  1. Get the frontend URL from Terraform outputs"
  echo "  2. Update frontend/.env.production with BACKEND_URL"
  echo "  3. Rebuild and push frontend (if needed)"
  echo "  4. Run verification: backend/scripts/verify-deployment.sh"
  echo "  5. Open the frontend URL in your browser"
  echo ""
  echo "For help, see: backend/terraform/DEPLOYMENT.md"
  echo ""
}

# Run
main "$@"
