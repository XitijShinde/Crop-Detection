import csv
import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MODELS = ROOT / "models"
DATASET = ROOT / "dataset" / "PlantDoc-Dataset"
NEGATIVES = ROOT / "tests" / "data" / "negatives"

needs_model = pytest.mark.skipif(not (MODELS / "best_model.pth").exists(), reason="trained model not present")


@pytest.fixture(scope="session")
def predictor():
    if not (MODELS / "best_model.pth").exists():
        pytest.skip("trained model not present")
    from src.predictor import Predictor
    return Predictor(MODELS)


@pytest.fixture(scope="session")
def app(predictor):
    from app import create_app
    a = create_app(predictor=predictor)
    a.config["TESTING"] = True
    return a


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def manifest():
    path = ROOT / "dataset" / "manifest.csv"
    if not path.exists():
        pytest.skip("dataset manifest not present")
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="session")
def test_image_path(manifest):
    row = next(r for r in manifest if r["partition"] == "test" and r["clean_test"] == "True")
    return DATASET / row["local_path"]


def jpeg_bytes(img: Image.Image, fmt="JPEG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture()
def textured_image():
    rng = np.random.default_rng(0)
    arr = (rng.random((256, 256, 3)) * 255).astype("uint8")
    return Image.fromarray(arr)
