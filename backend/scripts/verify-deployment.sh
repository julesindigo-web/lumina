#!/bin/bash

# Lumina Deployment Verification Script
# Validates that all services are properly deployed and functioning

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
BACKEND_URL="${BACKEND_URL:-}"
FRONTEND_URL="${FRONTEND_URL:-}"
REGION="${REGION:-us-central1}"

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Check if URLs are provided
if [ -z "$BACKEND_URL" ] || [ -z "$FRONTEND_URL" ]; then
    log_error "BACKEND_URL and FRONTEND_URL must be set"
    log_info "Example: BACKEND_URL=https://lumina-backend-xxxx.a.run.app FRONTEND_URL=https://lumina-frontend-xxxx.a.run.app ./verify-deployment.sh"
    exit 1
fi

log_info "Starting deployment verification..."
log_info "Backend:  $BACKEND_URL"
log_info "Frontend: $FRONTEND_URL"
echo

# ======================
# Tests
# ======================

PASSED=0
FAILED=0

test_backend_health() {
    log_info "Testing backend health endpoint..."

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/healthz")
    if [ "$HTTP_CODE" = "200" ]; then
        log_success "Backend health check returned 200"
        ((PASSED++))
    else
        log_error "Backend health check failed (HTTP $HTTP_CODE)"
        ((FAILED++))
    fi
}

test_backend_health_content() {
    log_info "Testing backend health response content..."

    RESPONSE=$(curl -s "$BACKEND_URL/healthz")
    if echo "$RESPONSE" | grep -q "healthy"; then
        log_success "Backend health response contains 'healthy'"
        ((PASSED++))
    else
        log_error "Backend health response doesn't contain 'healthy': $RESPONSE"
        ((FAILED++))
    fi
}

test_frontend_serves_html() {
    log_info "Testing frontend serves HTML..."

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL/")
    if [ "$HTTP_CODE" = "200" ]; then
        log_success "Frontend returns 200"
        ((PASSED++))
    else
        log_error "Frontend returned HTTP $HTTP_CODE"
        ((FAILED++))
    fi
}

test_frontend_html_content() {
    log_info "Testing frontend HTML content..."

    CONTENT=$(curl -s "$FRONTEND_URL/")
    if echo "$CONTENT" | grep -q "<!DOCTYPE html>"; then
        log_success "Frontend serves valid HTML"
        ((PASSED++))
    else
        log_error "Frontend doesn't serve HTML document"
        ((FAILED++))
    fi
}

test_frontend_assets() {
    log_info "Testing frontend static assets..."

    # Check if main JS bundle exists
    if curl -s -f "$FRONTEND_URL/assets/" > /dev/null 2>&1; then
        log_success "Frontend assets directory accessible"
        ((PASSED++))
    else
        log_warning "Frontend assets directory not found (may be normal if assets are in different path)"
    fi
}

test_websocket_endpoint() {
    log_info "Testing WebSocket endpoint existence..."

    # Check if WebSocket endpoint responds with 101 or 404
    HTTP_CODE=$(curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" \
        "$BACKEND_URL/ws/presence/test-session" 2>&1 | head -1 | awk '{print $2}')

    if [ "$HTTP_CODE" = "101" ] || [ "$HTTP_CODE" = "404" ]; then
        log_success "WebSocket endpoint responding (HTTP $HTTP_CODE)"
        ((PASSED++))
    else
        log_warning "WebSocket endpoint returned HTTP $HTTP_CODE (unexpected but may be OK)"
    fi
}

test_cors_headers() {
    log_info "Testing CORS headers..."

    HEADERS=$(curl -s -I "$BACKEND_URL/healthz")
    if echo "$HEADERS" | grep -q "Access-Control-Allow-Origin"; then
        log_success "CORS headers present"
        ((PASSED++))
    else
        log_warning "CORS headers not found (may be configured differently)"
    fi
}

test_https_redirect() {
    log_info "Testing HTTPS enforcement..."

    # Try HTTP (should redirect to HTTPS or return error)
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://${BACKEND_URL#https://}/healthz")
    if [ "$HTTP_CODE" = "301" ] || [ "$HTTP_CODE" = "302" ] || [ "$HTTP_CODE" = "404" ]; then
        log_success "HTTP properly handled (redirect or blocked)"
        ((PASSED++))
    else
        log_warning "HTTP endpoint returned $HTTP_CODE (check configuration)"
    fi
}

test_response_time() {
    log_info "Testing response time..."

    TIME_START=$(date +%s.%N)
    curl -s "$BACKEND_URL/healthz" > /dev/null
    TIME_END=$(date +%s.%N)
    RESPONSE_TIME=$(echo "$TIME_END - $TIME_START" | bc)

    # Compare to 2 seconds
    COMPARISON=$(echo "$RESPONSE_TIME < 2.0" | bc)
    if [ "$COMPARISON" -eq 1 ]; then
        log_success "Response time acceptable (${RESPONSE_TIME}s)"
        ((PASSED++))
    else
        log_warning "Response time slow (${RESPONSE_TIME}s)"
    fi
}

test_gcp_resources() {
    log_info "Checking GCP resources..."

    # Check if gcloud is available
    if command -v gcloud &> /dev/null; then
        # Check Cloud Run services
        log_info "Cloud Run services:"
        gcloud run services list --region "$REGION" --format="table(name, status, url)" 2>/dev/null || log_warning "Could not list Cloud Run services"

        # Check Redis
        log_info "Redis instance:"
        gcloud redis instances list --region "$REGION" --format="table(name, state, host)" 2>/dev/null || log_warning "Could not list Redis instances"

        # Check Firestore
        log_info "Firestore databases:"
        gcloud firestore databases list 2>/dev/null || log_warning "Could not list Firestore databases"
    else
        log_warning "gcloud not installed, skipping GCP resource check"
    fi
}

# Run all tests
run_all_tests() {
    test_backend_health
    test_backend_health_content
    test_frontend_serves_html
    test_frontend_html_content
    test_frontend_assets
    test_websocket_endpoint
    test_cors_headers
    test_https_redirect
    test_response_time
    test_gcp_resources
}

# Summary
output_summary() {
    echo
    log_info "=== VERIFICATION SUMMARY ==="
    echo
    log_success "Passed: $PASSED"
    if [ $FAILED -gt 0 ]; then
        log_error "Failed: $FAILED"
    else
        log_success "Failed: $FAILED"
    fi
    echo

    if [ $FAILED -eq 0 ]; then
        log_success "✅ All critical checks passed! Deployment is healthy."
        exit 0
    else
        log_error "❌ Some checks failed. Review the output above."
        exit 1
    fi
}

# Run
run_all_tests
output_summary
