# Contract: MNIST NodePort Inference

**Endpoint**: `POST http://172.30.2.59:30401/v1/models/mnist-serving:predict`

**Purpose**: Send preprocessed digit image to the MNIST model for inference.

## Request

### Headers

| Header | Value |
|--------|-------|
| Content-Type | application/json |

### Body

```json
{
  "instances": [
    [
      [[p_0_0], [p_0_1], ..., [p_0_27]],
      [[p_1_0], [p_1_1], ..., [p_1_27]],
      ...
      [[p_27_0], [p_27_1], ..., [p_27_27]]
    ]
  ]
}
```

- `instances`: Array of one or more inference requests
- Each instance: shape `[28, 28, 1]`, values normalized float32 in [0, 1]
- Total payload shape: `[1, 28, 28, 1]`

### Example

```json
{
  "instances": [[[[0.0], [0.1], ..., [0.8]], ...]]
}
```

## Response

### Success (200)

```json
{
  "predictions": [
    [p0, p1, p2, p3, p4, p5, p6, p7, p8, p9]
  ]
}
```

- `predictions`: Array of results (one per instance)
- Each result: Array of 10 floats — raw logits or softmax probabilities
- Predicted digit: index of the maximum value

### Example

```json
{
  "predictions": [[0.01, 0.02, 0.03, 0.85, 0.01, 0.02, 0.03, 0.01, 0.01, 0.01]]
}
```
→ Predicted digit: **3** (index 3 has highest value 0.85)

### Error (4xx/5xx)

TensorFlow Serving returns standard HTTP error codes with error details:

```json
{
  "error": "Malformed request: ..."
}
```

## Backend Transformation

The backend MUST transform the TF Serving response into the constitution-
compliant Prediction Result:

```json
{
  "prediction": 3,
  "probabilities": [0.01, 0.02, 0.03, 0.85, ...],
  "latency_ms": 15.2
}
```

Steps:
1. Apply softmax to logits if values are not already probabilities
2. Compute argmax for predicted digit
3. Measure wall-clock time for the HTTP call
