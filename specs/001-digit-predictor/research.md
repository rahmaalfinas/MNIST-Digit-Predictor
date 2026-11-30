# Research: Digit Predictor

## 1. MNIST NodePort (TensorFlow Serving) API Contract

**Decision**: Use the TensorFlow Serving REST API contract directly.

**Rationale**: The NodePort endpoint at
`http://172.30.2.59:30401/v1/models/mnist-serving:predict` follows the standard
TensorFlow Serving REST API format.

**Request format**:
- URL: `POST /v1/models/mnist-serving:predict`
- Body: `{"instances": [[[float]*28]*28]}`
  - Each instance is a 28x28 grayscale array (values 0.0–1.0 after normalization)
  - The outer array wraps a single prediction: `[1, 28, 28, 1]` shape

**Response format** (TensorFlow Serving):
```json
{
  "predictions": [[p0, p1, p2, p3, p4, p5, p6, p7, p8, p9]]
}
```
- Inner array is 10 float logits/probabilities for digits 0–9
- Predicted digit = argmax of the array

**Transformation needed**: Backend MUST transform the TF Serving response into
the constitution-defined contract:
```json
{
  "prediction": 3,
  "probabilities": [0.0, 0.0, 0.0, 0.9, 0.0, 0.0, 0.1, 0.0, 0.0, 0.0],
  "latency_ms": 12.5
}
```
- Softmax the logits to get proper probabilities
- argmax for predicted digit
- Track timing for latency_ms

**Alternatives considered**: None — the NodePort endpoint and its format are
externally fixed.

## 2. TailwindCSS Integration Approach

**Decision**: Use TailwindCSS Play CDN for v1.

**Rationale**: The Play CDN (`https://cdn.tailwindcss.com`) requires zero build
tooling and is ideal for a single-page prototype. It can be swapped for a build
step (PostCSS + Tailwind CLI) if needed later.

**Alternatives considered**: PostCSS build pipeline — adds complexity without
benefit for a single HTML page.

## 3. Canvas-to-Image Data Flow

**Decision**: Extract raw pixel data from the HTML canvas element via
`canvas.getContext('2d').getImageData()`, then downscale to 28x28 using
a canvas re-sampling step before sending to the backend.

**Rationale**: The browser Canvas API provides direct pixel access. We can draw
the canvas content onto an offscreen 28x28 canvas for a clean nearest-neighbor
or bilinear downsample, then extract the grayscale pixel array.

**Alternatives considered**:
- Sending full-resolution canvas to backend for server-side resize — adds
  network overhead and violates Principle I (preprocessing logic should be
  on backend? Actually, this is debatable). For v1, frontend sends the
  raw 28x28 pixel data as JSON to reduce backend complexity.

**Data flow**:
1. User draws on 280x280 canvas (10x scale for smooth drawing)
2. On predict: draw to offscreen 28x28 canvas → `getImageData()` → extract
   luminance → normalize to [0,1] → send as JSON array
3. Backend receives the 784-element array, reshapes to (1, 28, 28, 1)
4. Backend sends to NodePort with `{"instances": [[[float]*28]*28]}`

## 4. Image Upload Processing

**Decision**: Use the HTML File API + Canvas for client-side preview, then
send the raw file to the backend for server-side decoding and preprocessing.

**Rationale**: Server-side preprocessing ensures consistent handling
regardless of browser differences in image decoding. The backend uses Pillow
to decode, convert to grayscale, resize to 28x28, and normalize.

**Alternatives considered**:
- Client-side full preprocessing: less flexible, browser-specific quirks
- Send base64 to backend: larger payload, same end result
