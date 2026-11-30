# Feature Specification: Digit Predictor

**Feature Branch**: `001-digit-predictor`

**Created**: 2026-05-15

**Status**: Draft

**Input**: User description: "Build an interactive Digit Predictor web notebook. Users should be able to draw a digit on a canvas or upload image. ... Display predicted digit with a cute UI style."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Draw Digit on Canvas and Predict (Priority: P1)

A user navigates to the Digit Predictor page and draws a digit (0-9) on an
interactive canvas using their mouse or touch input. The system preprocesses the
drawing and sends it to the MNIST model endpoint. The predicted digit is
displayed with a playful, visually appealing result card.

**Why this priority**: Drawing on canvas is the primary and most interactive way
to use the predictor. This delivers the core value proposition immediately.

**Independent Test**: Can be fully tested by drawing a clear digit on the
canvas, clicking predict, and verifying a digit (0-9) is returned and displayed.

**Acceptance Scenarios**:

1. **Given** the app is loaded with a blank canvas, **When** the user draws a
   digit using mouse or touch, **Then** the canvas shows visible stroke marks
   matching the input.
2. **Given** a digit has been drawn on the canvas, **When** the user clicks the
   predict button, **Then** a predicted digit (0-9) is displayed along with
   confidence feedback within 5 seconds.
3. **Given** the canvas has content, **When** the user clicks the clear button,
   **Then** the canvas is reset to blank and any previous prediction result is
   cleared.

---

### User Story 2 - Upload Image for Prediction (Priority: P2)

A user uploads an image file (photograph or screenshot of a handwritten digit)
from their device. The system preprocesses the uploaded image through the same
pipeline and returns the prediction.

**Why this priority**: Image upload expands the use case beyond drawing,
allowing users to test with real handwritten digit images. It is a natural
extension of the canvas interaction.

**Independent Test**: Can be fully tested by uploading a PNG image of a hand-
written digit and verifying a correct prediction appears.

**Acceptance Scenarios**:

1. **Given** the app is loaded, **When** the user selects an image file via the
   file picker, **Then** the image is previewed on screen and the canvas is
   disabled while the uploaded image is shown.
2. **Given** an image has been uploaded, **When** the user clicks predict,
   **Then** the predicted digit is displayed with confidence feedback.
3. **Given** an image of a non-digit or corrupted file is uploaded, **When**
   the user clicks predict, **Then** a user-friendly error message explains
   the issue and suggests trying a different image.

---

### User Story 3 - Prediction History (Priority: P3)

The app maintains a visual history of recent predictions, showing the drawn/
uploaded image thumbnail, the predicted digit, and confidence score for each
past inference.

**Why this priority**: History adds a record of usage but is not essential for
the core prediction experience. Useful for comparison and tracking.

**Independent Test**: Can be fully tested by making 3+ consecutive predictions
and verifying all appear in the history list with correct thumbnails and labels.

**Acceptance Scenarios**:

1. **Given** the user has made at least one prediction, **When** they view the
   prediction history panel, **Then** each past prediction is shown as a card
   with the input image thumbnail, predicted digit, and confidence score.
2. **Given** there are multiple history entries, **When** the user clicks the
   clear history button, **Then** all entries are removed and the history panel
   shows an empty state message.

---

### Edge Cases

- **Empty canvas predict**: User clicks predict without drawing anything. System
  should show a prompt to draw or upload first.
- **Ambiguous drawing**: A very faint or incomplete drawing. System should still
  return a prediction (the model will have low confidence) and the UI should
  display confidence visually so the user can judge reliability.
- **Network failure**: The model endpoint is unreachable. UI shows a friendly
  retry message with a retry button.
- **Slow inference**: Response takes longer than 5 seconds. UI shows a loading
  spinner with a "still working" message.
- **Very large image upload**: User uploads a multi-megapixel image. The system
  should handle resizing gracefully without crashing.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to draw free-form strokes on a canvas using
  mouse or touch input
- **FR-002**: Users MUST be able to clear the canvas and start a new drawing
- **FR-003**: Users MUST be able to upload an image file (PNG or JPEG) from
  their device
- **FR-004**: The system MUST preprocess input (drawing or uploaded image) by
  resizing to 28x28 pixels, converting to grayscale, and normalizing pixel
  values
- **FR-005**: The system MUST send the preprocessed input to the MNIST model
  endpoint at `http://172.30.2.59:30401/v1/models/mnist-serving:predict` as a
  JSON payload with key `"instances"` containing the reshaped 4D tensor
  `(1, 28, 28, 1)`
- **FR-006**: The system MUST display the predicted digit (0-9) with a visual
  confidence indicator after receiving the model response
- **FR-007**: The system MUST handle network errors, model errors, and invalid
  responses with user-friendly error messages and retry capability
- **FR-008**: The system MUST present results in a visually appealing,
  playful UI style (rounded elements, subtle animations, encouraging feedback)
- **FR-009**: [P3] The system MAY maintain a session-level history of past
  predictions with thumbnails and results

### Key Entities

- **Canvas Drawing**: A rasterized 28x28 grayscale image derived from the
  user's free-form strokes on the drawing canvas
- **Uploaded Image**: A user-supplied image file (PNG/JPEG) that is resized
  and converted to a 28x28 grayscale tensor
- **Prediction Result**: The model output containing the predicted digit,
  per-class confidence scores (10 floats), and inference metadata
- **Prediction History (P3)**: A list of past predictions within the current
  session, each linked to its input preview and result

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can draw a digit and receive a prediction result within
  5 seconds from clicking the predict button
- **SC-002**: Users can upload an image and receive a prediction result within
  5 seconds from clicking the predict button
- **SC-003**: The system correctly preprocesses both canvas drawings and
  uploaded images into the required 28x28 grayscale format without distortion
- **SC-004**: Error scenarios (empty input, network failure, invalid image)
  display user-friendly messages in all cases
- **SC-005**: [P3] Prediction history accurately stores and displays at least
  20 past predictions within a single session

## Assumptions

- Users have a modern web browser with JavaScript and canvas support enabled
- Users have network connectivity to reach the MNIST model endpoint
- Image upload supports standard formats: PNG and JPEG
- The MNIST model endpoint is already deployed and accessible at the specified
  URL with the TensorFlow Serving REST API contract
- Mobile support (responsive layout) is in scope for canvas drawing via touch
- No user authentication or accounts are required — the app is a single-page
  public tool
- Prediction history is session-only (not persisted across page reloads) for v1
