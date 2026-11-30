import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_predict_canvas_missing_pixels(client):
    response = await client.post("/api/v1/predict/canvas", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_predict_canvas_wrong_pixel_count(client):
    response = await client.post("/api/v1/predict/canvas", json={"source": "canvas", "pixels": [0.0] * 100})
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_predict_canvas_happy_path(client):
    pixels = [0.0] * 784
    for i in range(784):
        pixels[i] = 0.5 if (i // 28 + i % 28) % 4 == 0 else 0.0
    response = await client.post("/api/v1/predict/canvas", json={"source": "canvas", "pixels": pixels})
    try:
        assert response.status_code == 200
        data = response.json()
        assert "prediction" in data
        assert "probabilities" in data
        assert "latency_ms" in data
        assert isinstance(data["prediction"], int)
        assert 0 <= data["prediction"] <= 9
    except AssertionError:
        if response.status_code == 502:
            pytest.skip("NodePort unreachable (expected in dev)")
        raise


@pytest.mark.asyncio
async def test_predict_upload_no_file(client):
    response = await client.post("/api/v1/predict/upload")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_predict_upload_happy_path(client):
    import struct, zlib
    raw = b''
    for y in range(28):
        raw += b'\x00'
        for x in range(28):
            raw += struct.pack('B', int(255 * ((x + y) % 4 == 0)))
    def create_png():
        def chunk(ctype, data):
            c = ctype + data
            return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
        sig = b'\x89PNG\r\n\x1a\n'
        ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 28, 28, 8, 0, 0, 0, 0))
        idat = chunk(b'IDAT', zlib.compress(raw))
        iend = chunk(b'IEND', b'')
        return sig + ihdr + idat + iend
    png_bytes = create_png()
    response = await client.post(
        "/api/v1/predict/upload",
        files={"file": ("test.png", png_bytes, "image/png")},
    )
    try:
        assert response.status_code == 200
        data = response.json()
        assert "prediction" in data
        assert "probabilities" in data
        assert "latency_ms" in data
    except AssertionError:
        if response.status_code == 502:
            pytest.skip("NodePort unreachable (expected in dev)")
        raise
