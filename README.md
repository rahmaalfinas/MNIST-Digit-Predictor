# MNIST Digit Predictor

A handwritten-digit recognition web app. Draw a digit (0–9) on a canvas or upload
an image, and the app sends it to a TensorFlow Serving model exposed through a
Kubernetes NodePort, returning the predicted digit with confidence scores.

The model was trained and served on **Kubeflow**; this repository is the web
application that consumes it. It was built with the help of **opencode** and
**spec-kit** using Spec-Driven Development (SDD).

## Architecture

```
Browser (canvas / image upload)
        │  POST /api/v1/predict
        ▼
FastAPI backend (backend/app)
        │  POST /v1/models/mnist-serving:predict
        ▼
TensorFlow Serving model on Kubeflow (via Kubernetes NodePort)
```

- **Frontend** — vanilla HTML/JS (`frontend/`): draw on a 28×28 canvas or upload
  an image, then request a prediction. Served as static files by the backend.
- **Backend** — FastAPI (`backend/app/`): validates and preprocesses the input
  into a `28×28×1` tensor, forwards it to the model endpoint, and returns the
  prediction, probabilities, and latency.
- **Specs** — the full SDD artifacts live in `specs/001-digit-predictor/`.

## Project structure

```
backend/
  app/
    main.py                 # FastAPI app, static frontend, /health
    routes/predict.py       # /api/v1/predict endpoints
    services/
      preprocessing.py      # canvas/image -> 28x28x1 tensor
      nodeport_client.py    # calls the TF Serving NodePort
  tests/                    # unit, contract, integration tests
frontend/
  index.html
  script.js
specs/001-digit-predictor/  # spec, plan, tasks, contracts, quickstart
```

## Run locally

```bash
# 1. Install dependencies
pip install -r backend/requirements.txt

# 2. Start the server (must run from backend/ so app.main resolves)
cd backend
uvicorn app.main:app --reload --port 8000
```

Then open http://localhost:8000, draw a digit, and click **Predict**.

### Configuration

The model endpoint defaults to the Kubeflow NodePort used during development.
Override it without touching code:

```bash
export NODEPORT_URL="http://<host>:<port>/v1/models/mnist-serving:predict"
```

`/health` reports service status. Predictions require the NodePort to be
reachable; the app returns a friendly error if it is not.

## Tests

```bash
cd backend
pytest tests/ -v
```

## Notes

- No credentials are required by the app; the model endpoint is an internal
  network address configured via `NODEPORT_URL`.
- Built with opencode + spec-kit. See `specs/001-digit-predictor/quickstart.md`
  for detailed usage and test scenarios.
