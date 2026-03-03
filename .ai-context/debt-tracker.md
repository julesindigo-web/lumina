# Technical Debt Tracker

## Current Debt (Pre-Implementation)

### None yet - starting fresh

## Planned Refactoring (Post-MVP)

### 1. Gemini API Client Abstraction
- **Why**: Three souls use different Gemini APIs but share common logic
- **What**: Create base `GeminiBaseClient` with shared methods
- **When**: After MVP working, before scaling
- **Effort**: Medium (2-3 days)

### 2. Message Queue Standardization
- **Why**: Currently using raw Pub/Sub, could benefit from schema validation
- **What**: Define protobuf schemas for all message types
- **When**: After MVP, before production
- **Effort**: Medium (2-3 days)

### 3. Frontend State Management
- **Why**: Three WebSocket streams may cause state inconsistencies
- **What**: Implement Zustand store with proper synchronization
- **When**: During frontend development
- **Effort**: Small (1-2 days)

### 4. Error Handling Consistency
- **Why**: Need uniform error handling across backend and frontend
- **What**: Define error types and error boundary patterns
- **When**: During implementation
- **Effort**: Small (ongoing)

### 5. Testing Infrastructure
- **Why**: Need comprehensive test coverage
- **What**: Set up pytest, coverage, integration test framework
- **When**: Immediately for new code
- **Effort**: Medium (3-4 days initial setup)

### 6. Performance Optimization
- **Why**: Particle system and WebSocket handling may need optimization
- **What**: Profile, identify bottlenecks, optimize
- **When**: After MVP functional
- **Effort**: Medium (2-3 days)

### 7. Terraform Modularization
- **Why**: Initial Terraform may be monolithic
- **What**: Split into modules: networking, compute, storage, IAM
- **When**: After infrastructure stable
- **Effort**: Medium (2-3 days)

## Debt Resolution Strategy

- **Priority 1**: Testing infrastructure (must have for production)
- **Priority 2**: Error handling consistency (reliability)
- **Priority 3**: Gemini API abstraction (maintainability)
- **Priority 4**: Performance optimization (user experience)
- **Priority 5**: Terraform modularization (devops)

## No-Go Areas

- **Never**: Hardcoded secrets, skipped tests, broken error handling
- **Avoid**: Over-engineering before MVP, premature optimization
- **Reject**: Monolithic code, unclear responsibilities, magic numbers
