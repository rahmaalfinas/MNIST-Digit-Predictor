---
description: "Task list for Digit Predictor feature"
---

# Tasks: Digit Predictor

**Input**: Design documents from `specs/001-digit-predictor/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are REQUIRED per Constitution Principle IV (TDD — non-negotiable).
Contract tests, integration tests, and unit tests are generated for each story.

**Organization**: Tasks are grouped by user story to enable independent
implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/app/`, `backend/tests/`, `frontend/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure: backend/app/routes/, backend/app/services/, backend/tests/contract/, backend/tests/integration/, backend/tests/unit/
- [x] T002 [P] Create backend/requirements.txt with fastapi, uvicorn[standard], httpx, pillow
- [x] T003 [P] Create frontend/index.html with TailwindCSS CDN boilerplate and viewport meta
- [x] T004 [P] Create frontend/script.js as full app with canvas drawing, upload, predict, history

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story
can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Implement FastAPI app entry point in backend/app/main.py with CORS middleware and static file mount for frontend/
- [x] T006 Implement preprocessing service in backend/app/services/preprocessing.py with functions: resize_to_28x28(), to_grayscale(), normalize(), reshape_to_tensor()
- [x] T007 [P] Write unit tests for preprocessing in backend/tests/unit/test_preprocessing.py (test resize, grayscale, normalize, reshape)
- [x] T008 Implement NodePort client in backend/app/services/nodeport_client.py with function: predict(tensor) -> calls http://172.30.2.59:30401/v1/models/mnist-serving:predict
- [x] T009 [P] Write contract test for NodePort request/response in backend/tests/contract/test_predict.py (validate payload format matches TensorFlow Serving contract)

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 — Canvas Draw & Predict (Priority: P1) 🎯 MVP

**Goal**: User draws a digit on canvas and receives a prediction result with
cute UI feedback

**Independent Test**: Draw a clear digit on the 280x280 canvas, click Predict,
verify predicted digit (0-9) and confidence appear on screen within 5 seconds

### Tests for User Story 1 ⚠️ (TDD — write these FIRST, ensure they FAIL before implementation)

- [x] T010 [P] [US1] Write contract test for POST /predict (canvas path) request/response in backend/tests/contract/test_predict.py
- [x] T011 [P] [US1] Write integration test for canvas draw → predict flow in backend/tests/integration/test_api.py

### Implementation for User Story 1

- [x] T012 [US1] Implement POST /predict canvas handler in backend/app/routes/predict.py (accept JSON with "pixels" array, call preprocessing + NodePort client, return PredictionResult)
- [x] T013 [US1] Register predict router in backend/app/main.py with prefix /api/v1
- [x] T014 [US1] Implement canvas drawing in frontend/script.js (280x280 canvas, mouse/touch events, clear button)
- [x] T015 [US1] Implement predict button handler in frontend/script.js (extract canvas pixels, POST to /api/v1/predict, display result)
- [x] T016 [US1] Style page with "cute UI" TailwindCSS in frontend/index.html (pastel palette, rounded corners, playful result card, loading spinner)

**Checkpoint**: At this point, User Story 1 should be fully functional and
testable independently

---

## Phase 4: User Story 2 — Image Upload & Predict (Priority: P2)

**Goal**: User uploads an image file and receives a prediction

**Independent Test**: Upload a PNG of a handwritten digit, click Predict,
verify result appears within 5 seconds

### Tests for User Story 2 ⚠️ (TDD — write these FIRST)

- [x] T017 [P] [US2] Write contract test for POST /predict (upload path) multipart request in backend/tests/contract/test_predict.py
- [x] T018 [P] [US2] Write integration test for upload → predict flow in backend/tests/integration/test_api.py

### Implementation for User Story 2

- [x] T019 [US2] Implement POST /predict upload handler in backend/app/routes/predict.py (accept multipart file, decode with Pillow, preprocess, call NodePort)
- [x] T020 [US2] Implement file upload UI in frontend/script.js (file input → preview thumbnail, disable canvas while showing upload)
- [x] T021 [US2] Add upload preview styling in frontend/index.html (thumbnail container, swap canvas/upload mode)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work
independently

---

## Phase 5: User Story 3 — Prediction History (Priority: P3)

**Goal**: App maintains a visual history of recent predictions in-session

**Independent Test**: Make 3+ predictions, verify all appear in history panel
with thumbnails and correct labels

### Tests for User Story 3 ⚠️ (TDD — write these FIRST)

- [ ] T022 [P] [US3] Write integration test for prediction history (requires Playwright setup — deferred)

### Implementation for User Story 3

- [x] T023 [US3] Implement prediction history store in frontend/script.js (array of {id, thumbnail, timestamp, result}, max 20 entries)
- [x] T024 [US3] Render history panel in frontend/index.html with TailwindCSS cards (thumbnail, predicted digit, confidence bar)
- [x] T025 [US3] Add clear history button handler in frontend/script.js
- [x] T026 [US3] Auto-push each new prediction result to history from predict handler

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Observability, containerization, and final polish per Constitution
Principles IV and V

- [x] T027 [P] Implement GET /health endpoint in backend/app/main.py returning {"status": "healthy", "timestamp": ...}
- [x] T028 [P] Add structured logging to backend/app/routes/predict.py (timestamp, request_id, prediction, latency_ms)
- [x] T029 Create backend/Dockerfile with Python 3.11-slim, install deps, run uvicorn
- [x] T030 Final TailwindCSS polish: responsive layout, error states styling, loading animations

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can proceed sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Phase 2 — No dependencies on other stories
- **User Story 2 (P2)**: Can start after Phase 2 — Independent of US1
- **User Story 3 (P3)**: Can start after Phases 3-4 complete — integrates with both
  US1 and US2 results

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Backend routes before frontend integration
- Core implementation before UI polish

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel
- All tests within a story marked [P] can run in parallel

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (Canvas Draw & Predict)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Demo ready after this step

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add US1 (Canvas Draw) → Test independently → Demo (MVP!)
3. Add US2 (Upload) → Test independently → Demo
4. Add US3 (History) → Test independently → Demo
5. Final polish pass

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
