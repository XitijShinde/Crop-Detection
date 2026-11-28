"""Upload validation: format, size, dimensions, corruption and blank/unusable images."""
from __future__ import annotations

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "bmp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "BMP", "MPO"}  # MPO = multi-picture JPEG from phones
MAX_FILE_BYTES = 10 * 1024 * 1024
MIN_SIDE = 64
MAX_PIXELS = 40_000_000
Image.MAX_IMAGE_PIXELS = MAX_PIXELS


class ValidationError(Exception):
    """Raised with a translatable message key when an upload is not usable."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass
class ValidatedImage:
    image: Image.Image
    width: int
    height: int


def allowed_extension(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_image_bytes(raw: bytes, filename: str = "") -> ValidatedImage:
    if not raw:
        raise ValidationError("err_empty_file")
    if len(raw) > MAX_FILE_BYTES:
        raise ValidationError("err_file_too_large")
    if filename and not allowed_extension(filename):
        raise ValidationError("err_unsupported_format")
    try:
        with Image.open(io.BytesIO(raw)) as probe:
            fmt = probe.format
            probe.verify()
        if fmt not in ALLOWED_FORMATS:
            raise ValidationError("err_unsupported_format")
        with Image.open(io.BytesIO(raw)) as im:
            im = ImageOps.exif_transpose(im)
            im.load()
            img = im.convert("RGB")
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise ValidationError("err_corrupted")

    w, h = img.size
    if min(w, h) < MIN_SIDE:
        raise ValidationError("err_too_small")
    if w * h > MAX_PIXELS:
        raise ValidationError("err_too_large_dimensions")
    check_usable(img)
    return ValidatedImage(img, w, h)


def _laplacian_var(gray: np.ndarray) -> float:
    """Variance of the 3x3 Laplacian (same kernel and reflect-101 border as cv2.Laplacian ksize=1)."""
    g = np.pad(gray.astype(np.float64), 1, mode="reflect")
    lap = g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:] - 4.0 * g[1:-1, 1:-1]
    return float(lap.var())


def check_usable(img: Image.Image) -> None:
    """Reject blank, almost uniform, extremely dark/bright or extremely blurred images."""
    small = img.copy()
    small.thumbnail((512, 512))
    gray = np.asarray(small.convert("L"))
    if gray.std() < 6.0:
        raise ValidationError("err_blank")
    mean = gray.mean()
    if mean < 12 or mean > 248:
        raise ValidationError("err_too_dark_or_bright")
    if _laplacian_var(gray) < 4.0:
        raise ValidationError("err_too_blurry")
