# Contract: Frontend ↔ Backend API

**Endpoint**: `POST /predict`

**Purpose**: Send canvas drawing or uploaded image from frontend to backend for
preprocessing and inference. Backend returns the prediction result.

## Request: Canvas Drawing

### Headers

| Header | Value |
|--------|-------|
| Content-Type | application/json |

### Body

```json
{
  "source": "canvas",
  "pixels": [0.0, 0.1, 0.2, ..., 0.9]
}
```

- `source`: Always `"canvas"`
- `pixels`: 784-element float array, values in [0, 1]
  - Row-major order from the 28x28 grayscale image

## Request: Image Upload

### Headers

| Header | Value |
|--------|-------|
| Content-Type | multipart/form-data |

### Body

| Field | Type | Description |
|-------|------|-------------|
| source | string | `"upload"` |
| file | file | Image file (PNG or JPEG, max 10 MB) |

## Response (Success 200)

```json
{
  "prediction": 3,
  "probabilities": [0.01, 0.02, 0.03, 0.85, 0.01, 0.02, 0.03, 0.01, 0.01, 0.01],
  "latency_ms": 15.2
}
```

| Field | Type | Description |
|-------|------|-------------|
| prediction | int (0-9) | The predicted digit |
| probabilities | float[10] | Confidence scores per class (sum to ~1.0) |
| latency_ms | float | Total inference time in milliseconds |

## Response (Error 4xx/5xx)

```json
{
  "detail": "No pixels provided"
}
```

## Health Check

**Endpoint**: `GET /health`

**Response (200)**:
```json
{
  "status": "healthy",
  "timestamp": "2026-05-15T12:00:00Z"
}
```
