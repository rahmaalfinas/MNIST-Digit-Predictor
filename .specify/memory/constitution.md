<!--
== Sync Impact Report ==
Version change: N/A (template) → 1.0.0
Modified principles: N/A (all new — initial constitution)
Added sections: Principles I–V, Technology Stack, Development Workflow, Governance
Removed sections: none
Templates:
  ✅ .specify/templates/plan-template.md (generic, no changes needed)
  ✅ .specify/templates/spec-template.md (generic, no changes needed)
  ✅ .specify/templates/tasks-template.md (generic, no changes needed)
Follow-up TODOs: none
-->

# MNIST Web Notebook Constitution

## Core Principles

### I. Python-First Backend
All backend logic MUST be implemented in Python 3.11+. The API layer MUST use
FastAPI for asynchronous request handling. Every endpoint MUST be self-contained,
independently testable, and documented via auto-generated OpenAPI schemas. No
backend code in other languages is permitted without a constitutional amendment.

Rationale: Python dominates the ML ecosystem, and FastAPI provides native async
support, automatic request validation via Pydantic, and OpenAPI documentation
generation — all critical for a model-serving web application.

### II. TailwindCSS Frontend
The web interface MUST use TailwindCSS for all styling. The frontend MUST be
responsive (mobile-first). No additional CSS frameworks or custom CSS files
shall be introduced unless explicitly justified via the complexity tracking
mechanism in the implementation plan. Utility classes MUST be preferred over
custom CSS.

Rationale: TailwindCSS provides a consistent, maintainable design system that
eliminates separate stylesheet files and reduces CSS bloat.

### III. MNIST NodePort Inference Contract (NON-NEGOTIABLE)
All model inference calls MUST strictly follow the MNIST NodePort
request-response structure:

- **Request**: POST `/predict` with JSON body containing image data as either a
  784-element float array (28x28 pixels flattened) or a base64-encoded PNG
  string.
- **Response**: JSON object containing:
  - `prediction`: Integer (0-9) representing the predicted digit
  - `probabilities`: Array of 10 floats for per-class confidence scores
  - `latency_ms`: Float representing inference time in milliseconds

Any deviation from this contract requires a constitutional amendment. Contract
tests MUST validate request serialization and response deserialization on both
the backend and frontend sides.

Rationale: The NodePort request-response pattern is the standard interface for
MNIST model serving in Kubernetes environments. Enforcing this contract ensures
interoperability between the frontend and backend regardless of implementation
details.

### IV. Test-Driven Development (NON-NEGOTIABLE)
TDD is mandatory for all functional code. The cycle MUST be: tests written →
user approved → tests fail → then implement. Integration tests MUST cover:
model inference endpoints, request-response contract compliance, and
frontend-backend data flow. Pytest is the required test framework.

Rationale: Testing against the MNIST NodePort contract catches serialization
mismatches between the Python backend and TailwindCSS frontend before they
reach users.

### V. Observability & Versioning
All inference API calls MUST be logged with structured logging including:
timestamp, request ID, model version, prediction result, and latency. The model
API version MUST follow semantic versioning aligned with the inference contract.
Every deployment MUST expose a `/health` endpoint and a `/metrics` endpoint for
monitoring.

Rationale: Observability is critical for debugging inference pipeline issues and
monitoring model performance in production-like environments.

## Technology Stack

The following technology choices are REQUIRED and MUST NOT be substituted
without a constitutional amendment:

- **Backend**: Python 3.11+, FastAPI, Pydantic for request/response models
- **Frontend**: TailwindCSS (CDN or build pipeline), vanilla HTML/JS
- **Inference**: MNIST model (PyTorch or TensorFlow) via the NodePort contract
- **Testing**: pytest, httpx (async API tests), Playwright (frontend integration)
- **Containerization**: Docker with multi-stage builds
- **Deployment**: Kubernetes with NodePort service for model inference endpoint

## Development Workflow

### Quality Gates
1. All code MUST pass linting (ruff for Python) before merge
2. Integration tests MUST pass before any merge to main branch
3. Inference contract tests MUST validate request-response structure on every PR
4. Frontend MUST render without console errors in Chromium and Firefox
5. Docker images MUST build successfully before deployment

### Commit Discipline
- Each commit MUST represent a single logical change
- Commit messages MUST follow conventional commits format
- No direct commits to main branch; feature branches require PR review
- All commits MUST pass linting before push

## Governance

This constitution supersedes all other project practices. Amendments require:
1. Written rationale describing the proposed change and its impact on the
   project
2. Review and approval by the project maintainer
3. Migration plan for any ongoing work affected by the change
4. Version bump per semantic versioning rules:
   - MAJOR: Backward-incompatible principle removal or redefinition
   - MINOR: New principle added or materially expanded guidance
   - PATCH: Clarifications, wording improvements, typo fixes, non-semantic
     refinements
5. Compliance review MUST be performed before each major release
6. All PRs and reviews MUST verify compliance with this constitution

**Version**: 1.0.0 | **Ratified**: 2026-05-15 | **Last Amended**: 2026-05-15
