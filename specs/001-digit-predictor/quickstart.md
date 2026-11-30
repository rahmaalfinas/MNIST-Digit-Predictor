# Quickstart: Digit Predictor

## Prerequisites

- Python 3.11+
- Access to MNIST NodePort at `http://172.30.2.59:30401`
- Modern web browser (Chrome, Firefox, Safari)

## Setup

```bash
# Clone and enter the project
cd mnist_web_model

# Install Python dependencies
pip install -r backend/requirements.txt

# Start the backend server
cd backend
uvicorn app.main:app --reload --port 8000
```

## Usage

1. Open `http://localhost:8000` in your browser
2. Draw a digit (0-9) on the canvas using mouse or touch
3. Click **Predict** to see the result
4. Optionally upload an image file instead of drawing

## Test Scenarios

### Scenario 1: Canvas Prediction (P1)
1. Open the app
2. Draw a clear digit "7" on the canvas
3. Click Predict
4. **Expected**: Result shows "7" with high confidence (>80%)

### Scenario 2: Image Upload (P2)
1. Open the app
2. Click upload and select a PNG image of a handwritten digit
3. Click Predict
4. **Expected**: Result shows the correct digit with confidence

### Scenario 3: Loading State
1. Draw on the canvas and click Predict
2. **Expected**: A spinner/loading indicator appears during inference

### Scenario 4: Error Handling (Empty Canvas)
1. Click Predict without drawing anything
2. **Expected**: An error message prompts to draw or upload first

### Scenario 5: NodePort Unreachable
1. Draw on canvas, click Predict while NodePort is down
2. **Expected**: Friendly error with retry button

## Verification

Run tests:
```bash
cd backend
pytest tests/ -v
```
