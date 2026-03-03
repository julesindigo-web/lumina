#!/bin/bash

# LUMINA Deployment Verification Script
# This script performs comprehensive health checks after deployment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
BACKEND_URL=""
FRONTEND_URL=""
REDIS_HOST=""
REDIS_PORT="6379"
VERBOSE=0

# Usage
usage() {
  echo "Usage: $0 [OPTIONS]"
  echo "Verify LUMINA deployment health"
  echo ""
  echo "Required:"
  echo "  --backend-url=<url>        Backend Cloud Run URL"
  echo "  --frontend-url=<url>       Frontend Cloud Run URL"
  echo ""
  echo "Optional:"
  echo "  --redis-host=<host>        Redis host (default: from Terraform output)"
  echo "  --redis-port=<port>        Redis port (default: 6379)"
  echo "  --verbose                  Enable verbose output"
  echo "  -h, --help                 Show this help message"
  exit 1
}

# Parse arguments
while [[ $# -gt 0 ]]; do
  case $1 in
    --backend-url=*)
      BACKEND_URL="${1#*=}"
      shift
      ;;
    --frontend-url=*)
      FRONTEND_URL="${1#*=}"
      shift
      ;;
    --redis-host=*)
      REDIS_HOST="${1#*=}"
      shift
      ;;
    --redis-port=*)
      REDIS_PORT="${1#*=}"
      shift
      ;;
    --verbose)
      VERBOSE=1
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

# Check required parameters
if [[ -z "$BACKEND_URL" || -z "$FRONTEND_URL" ]]; then
  echo -e "${RED}Error: --backend-url and --frontend-url are required${NC}"
  usage
fi

# Logging functions
log_info() {
  echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
  echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
  echo -e "${RED}[ERROR]${NC} $1"
}

log_success() {
  echo -e "${GREEN}[✓]${NC} $1"
}

log_fail() {
  echo -e "${RED}[✗]${NC} $1"
}

# Test HTTP endpoint
test_endpoint() {
  local url=$1
  local expected_status=$2
  local name=$3

  if [[ $VERBOSE -eq 1 ]]; then
    log_info "Testing $name: $url"
  fi

  local response
  local status_code

  response=$(curl -s -w "\n%{http_code}" "$url" 2>/dev/null || echo "000")
  status_code=$(echo "$response" | tail -n1)
  response_body=$(echo "$response" | sed '$d')

  if [[ "$status_code" == "$expected_status" ]]; then
    log_success "$name returned $status_code"
    if [[ $VERBOSE -eq 1 ]]; then
      echo "  Response: $response_body"
    fi
    return 0
  else
    log_fail "$name returned $status_code (expected $expected_status)"
    if [[ -n "$response_body" ]]; then
      echo "  Response: $response_body"
    fi
    return 1
  fi
}

# Test WebSocket connection
test_websocket() {
  local url=$1
  local name=$2

  log_info "Testing $name: $url"

  # Use wscat if available, otherwise use Python
  if command -v wscat &> /dev/null; then
    timeout 5 wscat -c "$url" <<< '{"type":"ping"}' 2>/dev/null && \
      log_success "$name connected successfully" && return 0 || \
      { log_fail "$name connection failed"; return 1; }
  else
    # Fallback to Python websockets
    python3 -c "
import asyncio
import websockets
import sys

async def test():
  try:
    async with websockets.connect('$url', close_timeout=5) as ws:
      await ws.send('{\"type\":\"ping\"}')
      response = await asyncio.wait_for(ws.recv(), timeout=5)
      print('SUCCESS')
      sys.exit(0)
  except Exception as e:
    print(f'ERROR: {e}')
    sys.exit(1)

asyncio.run(test())
" 2>/dev/null && log_success "$name connected successfully" && return 0 || \
    { log_fail "$name connection failed"; return 1; }
  fi
}

# Test Redis connection
test_redis() {
  local host=$1
  local port=$2
  local name="Redis Connection"

  log_info "Testing $name: $host:$port"

  if command -v redis-cli &> /dev/null; then
    timeout 5 redis-cli -h "$host" -p "$port" ping 2>/dev/null | grep -q "PONG" && \
      log_success "$name responded" && return 0 || \
      { log_fail "$name failed"; return 1; }
  else
    log_warn "redis-cli not installed, skipping Redis test"
    return 0
  fi
}

# Test GCP resources via gcloud
test_gcp_resource() {
  local resource_type=$1
  local resource_name=$2
  local name="GCP $resource_type"

  log_info "Checking $name: $resource_name"

  case $resource_type in
    "firestore")
      gcloud firestore databases describe --region=us-central1 2>/dev/null | grep -q "name" && \
        log_success "$name exists" && return 0 || \
        { log_fail "$name not found"; return 1; }
      ;;
    "pubsub_topic")
      gcloud pubsub topics describe "$resource_name" 2>/dev/null && \
        log_success "$name exists" && return 0 || \
        { log_fail "$name not found"; return 1; }
      ;;
    "storage_bucket")
      gsutil ls "gs://$resource_name" &>/dev/null && \
        log_success "$name exists" && return 0 || \
        { log_fail "$name not found"; return 1; }
      ;;
    "cloud_run")
      gcloud run services describe "$resource_name" --region us-central1 2>/dev/null && \
        log_success "$name exists" && return 0 || \
        { log_fail "$name not found"; return 1; }
      ;;
    *)
      log_warn "Unknown resource type: $resource_type"
      return 0
      ;;
  esac
}

# Main verification
main() {
  echo "========================================"
  echo "LUMINA Deployment Verification"
  echo "========================================"
  echo ""

  local all_passed=0
  local tests_run=0

  # 1. Backend Health
  echo "1. Backend Health Checks"
  echo "------------------------"
  test_endpoint "$BACKEND_URL/healthz" "200" "Backend /healthz" || all_passed=1
  tests_run=$((tests_run + 1))

  # Test WebSocket endpoints
  test_websocket "$BACKEND_URL/ws/presence/test-session" "Presence WebSocket" || all_passed=1
  tests_run=$((tests_run + 1))

  test_websocket "$BACKEND_URL/ws/chronicle/test-session" "Chronicle WebSocket" || all_passed=1
  tests_run=$((tests_run + 1))

  test_websocket "$BACKEND_URL/ws/conductor/test-session" "Conductor WebSocket" || all_passed=1
  tests_run=$((tests_run + 1))

  echo ""

  # 2. Frontend Health
  echo "2. Frontend Health Checks"
  echo "-------------------------"
  test_endpoint "$FRONTEND_URL" "200" "Frontend homepage" || all_passed=1
  tests_run=$((tests_run + 1))

  # Check for static assets
  test_endpoint "$FRONTEND_URL/assets/" "200" "Frontend assets" || all_passed=1
  tests_run=$((tests_run + 1))

  echo ""

  # 3. Redis Connection
  if [[ -n "$REDIS_HOST" ]]; then
    echo "3. Redis Connection"
    echo "------------------"
    test_redis "$REDIS_HOST" "$REDIS_PORT" "Redis" || all_passed=1
    tests_run=$((tests_run + 1))
    echo ""
  fi

  # 4. GCP Resources
  echo "4. GCP Infrastructure"
  echo "--------------------"

  # Extract service names from URLs
  local backend_service=$(echo "$BACKEND_URL" | sed -E 's|https://([^/]+)/.*|\1|')
  local frontend_service=$(echo "$FRONTEND_URL" | sed -E 's|https://([^/]+)/.*|\1|')

  test_gcp_resource "cloud_run" "$backend_service" || all_passed=1
  tests_run=$((tests_run + 1))

  test_gcp_resource "cloud_run" "$frontend_service" || all_passed=1
  tests_run=$((tests_run + 1))

  test_gcp_resource "firestore" "lumina" || all_passed=1
  tests_run=$((tests_run + 1))

  # Get Redis instance name from Terraform output if available
  if [[ -d "backend/terraform" ]]; then
    local redis_name=$(cd backend/terraform && terraform output -raw redis_host 2>/dev/null | sed 's/\./_/g' | sed 's/^/lumina-redis-/' || echo "")
    if [[ -n "$redis_name" ]]; then
      test_gcp_resource "redis" "$redis_name" || all_passed=1
      tests_run=$((tests_run + 1))
    fi
  fi

  test_gcp_resource "storage_bucket" "lumina-assets-*" || all_passed=1
  tests_run=$((tests_run + 1))

  # Test Pub/Sub topics
  for topic in presence-events chronicle-events conductor-actions session-updates; do
    test_gcp_resource "pubsub_topic" "$topic" || all_passed=1
    tests_run=$((tests_run + 1))
  done

  echo ""

  # 5. Latency Tests
  echo "5. Performance Metrics"
  echo "----------------------"

  local backend_latency=$(curl -s -o /dev/null -w "%{time_total}" "$BACKEND_URL/healthz")
  local frontend_latency=$(curl -s -o /dev/null -w "%{time_total}" "$FRONTEND_URL")

  log_info "Backend latency: ${backend_latency}s"
  log_info "Frontend latency: ${frontend_latency}s"

  # Check if latency is acceptable (< 1s for backend, < 2s for frontend)
  if (( $(echo "$backend_latency < 1.0" | bc -l 2>/dev/null || echo "$backend_latency < 1.0" | awk '{print ($1 < 1)}') )); then
    log_success "Backend latency is acceptable (< 1s)"
  else
    log_warn "Backend latency is high (>= 1s)"
  fi

  if (( $(echo "$frontend_latency < 2.0" | bc -l 2>/dev/null || echo "$frontend_latency < 2.0" | awk '{print ($1 < 2)}') )); then
    log_success "Frontend latency is acceptable (< 2s)"
  else
    log_warn "Frontend latency is high (>= 2s)"
  fi

  tests_run=$((tests_run + 1))

  echo ""

  # Summary
  echo "========================================"
  echo "Verification Summary"
  echo "========================================"
  echo "Total tests: $tests_run"
  echo ""

  if [[ $all_passed -eq 0 ]]; then
    log_success "All checks passed! ✅"
    echo ""
    echo "LUMINA deployment is healthy and ready to use."
    echo ""
    echo "Next steps:"
    echo "  1. Open $FRONTEND_URL in your browser"
    echo "  2. Test camera, microphone, and screen sharing"
    echo "  3. Verify all three souls are active"
    echo "  4. Check Cloud Monitoring for metrics"
    echo ""
    exit 0
  else
    log_error "Some checks failed! ❌"
    echo ""
    echo "Please review the errors above and:"
    echo "  1. Check Cloud Run logs: gcloud run services logs tail <service> --region us-central1"
    echo "  2. Verify Terraform outputs: cd backend/terraform && terraform output"
    echo "  3. Check service account IAM permissions"
    echo "  4. Ensure all environment variables are set correctly"
    echo ""
    exit 1
  fi
}

# Run main
main "$@"
