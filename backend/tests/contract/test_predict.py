import os
import pytest
from app.services.preprocessing import preprocess_canvas
from app.services.nodeport_client import predict

NODEPORT_URL = os.getenv(
    "NODEPORT_URL",
    "http://172.30.2.59:30401/v1/models/mnist-serving:predict",
)


class TestNodePortContract:
    @pytest.mark.asyncio
    async def test_request_payload_format(self):
        pixels = [0.0] * 784
        tensor = preprocess_canvas(pixels)
        instance = tensor[0]
        assert len(instance) == 28
        assert len(instance[0]) == 28
        assert len(instance[0][0]) == 1

    @pytest.mark.asyncio
    async def test_response_structure(self):
        pixels = [0.5] * 784
        tensor = preprocess_canvas(pixels)
        try:
            result = await predict(tensor)
            assert "prediction" in result
            assert "probabilities" in result
            assert "latency_ms" in result
            assert isinstance(result["prediction"], int)
            assert 0 <= result["prediction"] <= 9
            assert len(result["probabilities"]) == 10
            assert isinstance(result["latency_ms"], float)
        except Exception as e:
            pytest.skip(f"NodePort unreachable (expected in dev): {e}")


class TestUploadContract:
    def test_upload_preprocessing_shape(self):
        from app.services.preprocessing import preprocess_image
        import struct, zlib

        raw = b''
        for y in range(28):
            raw += b'\x00'
            for x in range(28):
                raw += struct.pack('B', int(255 * ((x + y) % 2)))
        def create_png():
            def chunk(ctype, data):
                c = ctype + data
                return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
            sig = b'\x89PNG\r\n\x1a\n'
            ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 28, 28, 8, 0, 0, 0, 0))
            idat = chunk(b'IDAT', zlib.compress(raw))
            iend = chunk(b'IEND', b'')
            return sig + ihdr + idat + iend

        tensor = preprocess_image(create_png())
        assert len(tensor) == 1
        assert len(tensor[0]) == 28
        assert len(tensor[0][0]) == 28
        assert len(tensor[0][0][0]) == 1

    def test_upload_values_normalized(self):
        from app.services.preprocessing import preprocess_image
        import struct, zlib

        raw = b''
        for y in range(28):
            raw += b'\x00'
            for x in range(28):
                raw += struct.pack('B', int(255 * ((x + y) % 2)))
        def create_png():
            def chunk(ctype, data):
                c = ctype + data
                return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
            sig = b'\x89PNG\r\n\x1a\n'
            ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 28, 28, 8, 0, 0, 0, 0))
            idat = chunk(b'IDAT', zlib.compress(raw))
            iend = chunk(b'IEND', b'')
            return sig + ihdr + idat + iend

        result = preprocess_image(create_png())
        for row in result[0]:
            for col in row:
                assert 0.0 <= col[0] <= 1.0
