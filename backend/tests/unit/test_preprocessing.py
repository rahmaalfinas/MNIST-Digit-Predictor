import pytest
from app.services.preprocessing import preprocess_canvas, preprocess_image


class TestPreprocessCanvas:
    def test_returns_correct_shape(self):
        pixels = [0.5] * 784
        result = preprocess_canvas(pixels)
        assert len(result) == 1
        assert len(result[0]) == 28
        assert len(result[0][0]) == 28
        assert len(result[0][0][0]) == 1

    def test_raises_on_wrong_length(self):
        with pytest.raises(ValueError, match="Expected 784 pixels"):
            preprocess_canvas([0.0] * 100)

    def test_preserves_values(self):
        pixels = [float(i % 256) / 255.0 for i in range(784)]
        result = preprocess_canvas(pixels)
        for row in range(28):
            for col in range(28):
                assert result[0][row][col][0] == pytest.approx(pixels[row * 28 + col])


class TestPreprocessImage:
    def test_returns_correct_shape_from_png(self):
        import struct
        import zlib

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

        png_bytes = create_png()
        result = preprocess_image(png_bytes)
        assert len(result) == 1
        assert len(result[0]) == 28
        assert len(result[0][0]) == 28
        assert len(result[0][0][0]) == 1

    def test_all_values_in_range(self):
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
