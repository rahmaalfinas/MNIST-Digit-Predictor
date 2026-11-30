from io import BytesIO
from PIL import Image


def preprocess_canvas(pixels: list[float]) -> list[list[list[float]]]:
    if len(pixels) != 784:
        raise ValueError(f"Expected 784 pixels, got {len(pixels)}")
    tensor = []
    for row in range(28):
        r = []
        for col in range(28):
            r.append([pixels[row * 28 + col]])
        tensor.append(r)
    return [tensor]


def preprocess_image(file_bytes: bytes) -> list[list[list[float]]]:
    img = Image.open(BytesIO(file_bytes)).convert('L')
    img = img.resize((28, 28), Image.LANCZOS)
    pixels = list(img.getdata())
    normalized = [1.0 - p / 255.0 for p in pixels]
    return preprocess_canvas(normalized)
