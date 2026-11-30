import time
import uuid
import logging
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from app.services.preprocessing import preprocess_canvas, preprocess_image
from app.services.nodeport_client import predict as nodeport_predict

router = APIRouter()
logger = logging.getLogger(__name__)

MODEL_VERSION = "1.0.0"


class CanvasPredictRequest(BaseModel):
    source: str
    pixels: list[float]


class PredictionResult(BaseModel):
    prediction: int
    probabilities: list[float]
    latency_ms: float


@router.post("/predict/canvas", response_model=PredictionResult)
async def predict_canvas(body: CanvasPredictRequest):
    request_id = str(uuid.uuid4())[:8]
    start = time.time()

    if not body.pixels:
        raise HTTPException(status_code=400, detail="No pixels provided")
    if len(body.pixels) != 784:
        raise HTTPException(status_code=400, detail=f"Expected 784 pixels, got {len(body.pixels)}")
    tensor = preprocess_canvas(body.pixels)

    try:
        result = await nodeport_predict(tensor)
    except Exception as e:
        logger.error(f"req={request_id} model={MODEL_VERSION} NodePort error: {e}")
        raise HTTPException(status_code=502, detail=f"Inference service error: {str(e)}")

    elapsed = time.time() - start
    logger.info(
        f"req={request_id} model={MODEL_VERSION} source=canvas "
        f"prediction={result['prediction']} "
        f"latency_ms={result['latency_ms']} total_ms={round(elapsed * 1000, 1)}"
    )
    return PredictionResult(**result)


@router.post("/predict/upload", response_model=PredictionResult)
async def predict_upload(file: UploadFile = File(...)):
    request_id = str(uuid.uuid4())[:8]
    start = time.time()

    if file.size and file.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10 MB)")
    contents = await file.read()
    tensor = preprocess_image(contents)

    try:
        result = await nodeport_predict(tensor)
    except Exception as e:
        logger.error(f"req={request_id} model={MODEL_VERSION} NodePort error: {e}")
        raise HTTPException(status_code=502, detail=f"Inference service error: {str(e)}")

    elapsed = time.time() - start
    logger.info(
        f"req={request_id} model={MODEL_VERSION} source=upload "
        f"prediction={result['prediction']} "
        f"latency_ms={result['latency_ms']} total_ms={round(elapsed * 1000, 1)}"
    )
    return PredictionResult(**result)
