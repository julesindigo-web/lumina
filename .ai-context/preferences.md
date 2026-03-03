# Project Preferences

## Design Philosophy

- **Sentient Glass UI**: Glassmorphism that breathes and responds to AI state
- **Zero Keystrokes**: User never types commands; AI anticipates needs
- **Proactive Intelligence**: AI speaks first, creates before asked, acts autonomously
- **Sovereign Agent**: Not an assistant. Not a chatbot. A presence.

## Technical Constraints

1. **Google Cloud Mandatory**: All infrastructure must be on GCP for hackathon compliance
2. **Modern Stack 2026**: React 19, Vite 6, Tailwind 4, FastAPI latest, Python 3.12+
3. **Real-time Everything**: WebSocket streaming, no polling
4. **Production Ready**: No placeholders, no "demo mode", fully functional
5. **Scalable Architecture**: Must handle 1000+ concurrent sessions

## Quality Standards

- **Zero Bugs**: All code must pass tests before commit
- **100% Type Safety**: Python type hints, TypeScript strict mode
- **Comprehensive Error Handling**: No unhandled exceptions
- **Security First**: No hardcoded secrets, proper IAM, input validation
- **Performance**: <100ms latency for interactive features
- **Accessibility**: WCAG 2.1 AA compliance

## Development Workflow

1. **Plan**: Read blueprint, understand requirements, create todo list
2. **Architect**: Design system, choose patterns, document decisions
3. **Implement**: Write code with type safety and tests
4. **Verify**: Run tests, check security, validate performance
5. **Refine**: Polish UI, optimize, add documentation
6. **Commit**: Git commit with semantic messages
7. **Update Context**: Keep ai-context files current

## Git Workflow

- Branch strategy: `feature/{description}`, `fix/{issue}`, `refactor/{area}`
- Commit messages: `type(scope): description` (conventional commits)
- Every commit must be tested and working
- No broken states in main branch

## Testing Requirements

- Unit tests: 70% coverage minimum
- Integration tests: 25% coverage
- E2E tests: 5% coverage for critical paths
- Property-based tests for core algorithms
- All tests must pass before commit

## Code Style

- Python: Black formatter, isort, flake8
- TypeScript: ESLint, Prettier
- Follow existing patterns in codebase
- Self-documenting code with clear names
- Comments only for "why", not "what"

## User Preferences

- **Language**: English for code/comments, Indonesian for explanations if needed
- **Communication**: Direct, technical, no fluff
- **Updates**: Progress reports after each phase
- **Verification**: Always show test results before proceeding
