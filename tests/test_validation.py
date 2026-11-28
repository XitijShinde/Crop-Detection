import pytest
from PIL import Image

from conftest import jpeg_bytes
from src.image_validation import MAX_FILE_BYTES, ValidationError, allowed_extension, validate_image_bytes


def code_of(raw, name="leaf.jpg"):
    with pytest.raises(ValidationError) as e:
        validate_image_bytes(raw, name)
    return e.value.code


def test_valid_jpeg_and_png(textured_image):
    for fmt, name in (("JPEG", "a.jpg"), ("PNG", "a.png"), ("WEBP", "a.webp"), ("BMP", "a.bmp")):
        v = validate_image_bytes(jpeg_bytes(textured_image, fmt), name)
        assert (v.width, v.height) == (256, 256)
        assert v.image.mode == "RGB"


def test_extension_rules():
    assert allowed_extension("x.JPG") and allowed_extension("x.jpeg") and allowed_extension("x.webp")
    assert not allowed_extension("x.gif") and not allowed_extension("x.pdf") and not allowed_extension("noext")


def test_unsupported_extension(textured_image):
    assert code_of(jpeg_bytes(textured_image), "leaf.gif") == "err_unsupported_format"


def test_non_image_with_image_extension():
    assert code_of(b"this is not an image at all" * 20) == "err_corrupted"


def test_truncated_jpeg_is_corrupted(textured_image):
    raw = jpeg_bytes(textured_image)
    assert code_of(raw[: len(raw) // 3]) == "err_corrupted"


def test_gif_content_rejected(textured_image):
    assert code_of(jpeg_bytes(textured_image, "GIF"), "x.jpg") == "err_unsupported_format"


def test_empty_and_oversized():
    assert code_of(b"") == "err_empty_file"
    assert code_of(b"0" * (MAX_FILE_BYTES + 1)) == "err_file_too_large"


def test_too_small(textured_image):
    assert code_of(jpeg_bytes(textured_image.resize((40, 40)))) == "err_too_small"


def test_blank_image_rejected():
    assert code_of(jpeg_bytes(Image.new("RGB", (300, 300), (120, 160, 90)))) == "err_blank"


def test_black_image_rejected():
    assert code_of(jpeg_bytes(Image.new("RGB", (300, 300), (0, 0, 0)))) == "err_blank"


def test_real_dataset_image_passes(test_image_path):
    v = validate_image_bytes(test_image_path.read_bytes(), "leaf.jpg")
    assert min(v.width, v.height) >= 64
