# Data Model: Digit Predictor

## Entities

### Canvas Drawing

| Field | Type | Description |
|-------|------|-------------|
| pixels | float[784] | 28x28 grayscale pixel values normalized to [0, 1] |
| source | string | Always `"canvas"` |

Validation:
- Array length MUST be exactly 784
- All values MUST be in range [0.0, 1.0]

### Uploaded Image

| Field | Type | Description |
|-------|------|-------------|
| filename | string | Original filename from user's device |
| mime_type | string | MIME type (image/png or image/jpeg) |
| raw_bytes | bytes | Raw file content |

Validation:
- File size MUST be ≤ 10 MB
- MIME type MUST be image/png or image/jpeg

### Preprocessed Input

| Field | Type | Description |
|-------|------|-------------|
| tensor | float[1][28][28][1] | 4D tensor ready for NodePort inference |
| source | string | `"canvas"` or `"upload"` |

Derived from Canvas Drawing or Uploaded Image via the preprocessing pipeline.

### Prediction Result

| Field | Type | Description |
|-------|------|-------------|
| prediction | int (0-9) | Predicted digit (argmax of probabilities) |
| probabilities | float[10] | Per-class confidence scores (summing to 1.0) |
| latency_ms | float | Inference time in milliseconds |
| source | string | `"canvas"` or `"upload"` |

### Prediction History Entry (P3)

| Field | Type | Description |
|-------|------|-------------|
| id | int | Auto-incrementing session ID |
| timestamp | string | ISO 8601 timestamp |
| input_thumbnail | string | Data URL of 28x28 input preview |
| result | PredictionResult | The prediction output |

## State Transitions

```
[Idle] ──draw/upload──> [Input Ready]
                         │
                         ├─ predict ──> [Loading] ──success──> [Result Displayed]
                         │                              └─error──> [Error State]
                         │
                         └─ clear ──> [Idle]

[Result Displayed] ──clear/new draw──> [Idle]
[Error State] ──retry──> [Loading]
              ──clear──> [Idle]
```

## Relationships

- Canvas Drawing → Preprocessed Input (1:1, via preprocessing)
- Uploaded Image → Preprocessed Input (1:1, via preprocessing)
- Preprocessed Input → Prediction Result (1:1, via NodePort inference)
- Prediction Result → Prediction History Entry (1:0..1, only when P3 enabled)
