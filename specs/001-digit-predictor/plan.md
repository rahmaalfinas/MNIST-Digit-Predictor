# Implementation Plan: Digit Predictor

**Branch**: `001-digit-predictor` | **Date**: 2026-05-15 | **Spec**: specs/001-digit-predictor/spec.md

**Input**: Feature specification from `specs/001-digit-predictor/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build an interactive single-page web notebook where users draw a digit on a
canvas or upload an image. The Python backend preprocesses the input (resize to
28x28, grayscale, normalize), sends it to the external MNIST NodePort endpoint,
and returns the predicted digit with confidence scores displayed in a playful UI.

## Technical Context

**Language/Version**: Python 3.11+ (backend), HTML/JS (frontend)

**Primary Dependencies**: FastAPI, Pydantic, httpx, TailwindCSS (via CDN)

**Storage**: N/A — session-only, no persistence layer

**Testing**: pytest, httpx (async backend tests), Playwright (frontend integration — pending setup)

**Target Platform**: Modern web browsers (Chrome, Firefox, Safari) on desktop
and mobile

**Project Type**: Web application (backend API + frontend SPA)

**Performance Goals**: Prediction result displayed within 5 seconds of clicking
predict (from spec SC-001, SC-002)

**Constraints**: Single-page public tool, no auth, must call NodePort at
http://172.30.2.59:30401/v1/models/mnist-serving:predict with the TensorFlow
Serving REST API contract

**Scale/Scope**: Single concurrent user, session-only history

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Python-First Backend | ✅ PASS | Backend will use Python + FastAPI as required |
| II. TailwindCSS Frontend | ✅ PASS | Frontend will use TailwindCSS via CDN |
| III. MNIST NodePort Contract | ✅ PASS | The entire feature implements this contract |
| IV. Test-Driven Development | ✅ PASS | TDD will be followed; contract + integration tests required |
| V. Observability & Versioning | ✅ PASS | Structured logging on backend proxy calls; /health endpoint |

**Gate decision**: All gates pass. Proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/001-digit-predictor/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry, static file mount
│   ├── routes/
│   │   ├── __init__.py
│   │   └── predict.py       # POST /predict endpoint
│   └── services/
│       ├── __init__.py
│       └── preprocessing.py # Resize, grayscale, normalize pipeline
├── frontend/
│   ├── index.html           # SPA with canvas + upload + results display
│   └── script.js            # Canvas drawing, file upload, API calls, UI logic
├── tests/
│   ├── contract/
│   │   └── test_predict.py  # Contract tests for NodePort request/response
│   ├── integration/
│   │   └── test_api.py      # End-to-end API integration tests
│   └── unit/
│       └── test_preprocessing.py  # Preprocessing pipeline unit tests
├── Dockerfile
└── requirements.txt
```

**Structure Decision**: Web application (backend + frontend). Backend serves
the static frontend and proxies inference requests to the MNIST NodePort.
Frontend is a TailwindCSS SPA with canvas drawing and image upload.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All gates pass cleanly.

## Next Steps

1. **Phase 0**: Research unknowns — verify NodePort response format, CDN
   TailwindCSS approach, canvas-to-image preprocessing
2. **Phase 1**: Data model, contracts (NodePort request/response schema),
   quickstart guide
3. **Phase 2**: Task generation via `/speckit.tasks`
