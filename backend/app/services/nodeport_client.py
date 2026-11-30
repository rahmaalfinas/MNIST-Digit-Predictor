import os
import time
import logging
import httpx

NODEPORT_URL = os.getenv(
    "NODEPORT_URL",
    "http://172.30.2.59:30401/v1/models/mnist-serving:predict",
)
TIMEOUT_SEC = 10.0

logger = logging.getLogger(__name__)


async def predict(tensor: list) -> dict:
    payload = {"instances": tensor}
    headers = {"Content-Type": "application/json"}
    start = time.time()
    async with httpx.AsyncClient(timeout=TIMEOUT_SEC) as client:
        response = await client.post(NODEPORT_URL, json=payload, headers=headers)
        elapsed = time.time() - start
    response.raise_for_status()
    result = response.json()
    predictions = result.get("predictions", [])
    if not predictions:
        raise ValueError("Empty predictions from NodePort")
    probs = predictions[0]
    prediction = probs.index(max(probs))
    return {
        "prediction": prediction,
        "probabilities": probs,
        "latency_ms": round(elapsed * 1000, 2),
    }
