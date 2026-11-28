"""ONNX deployment backend: must behave exactly like the PyTorch model."""
import io
import json

import pytest
from PIL import Image

from conftest import DATASET, MODELS, NEGATIVES, ROOT

pytestmark = pytest.mark.skipif(not (MODELS / "classifier.onnx").exists(), reason="ONNX models not exported")


@pytest.fixture(scope="module")
def onnx_predictor():
    pytest.importorskip("onnxruntime")
    from src.onnx_predictor import OnnxPredictor
    return OnnxPredictor(MODELS)


def test_onnx_matches_pytorch(onnx_predictor, predictor, manifest):
    rows = [r for r in manifest if r["partition"] == "test"][:40]
    for r in rows:
        img = Image.open(DATASET / r["local_path"])
        a, b = predictor.predict(img), onnx_predictor.predict(img)
        assert a["top_predictions"][0]["class_name"] == b["top_predictions"][0]["class_name"]
        assert a["status"] == b["status"]
        assert abs(a["confidence"] - b["confidence"]) < 1e-3
        assert abs(a["domain_similarity"] - b["domain_similarity"]) < 1e-3


def test_full_parity_report():
    rep = json.loads((ROOT / "reports" / "onnx_parity.json").read_text())
    assert rep["same_top1"] == rep["images"] and rep["same_policy_status"] == rep["images"]


def test_onnx_rejects_unrelated_image(onnx_predictor):
    if not (NEGATIVES / "lake_1.jpg").exists():
        pytest.skip("negative images not downloaded")
    assert onnx_predictor.predict(Image.open(NEGATIVES / "lake_1.jpg"))["status"] == "uncertain"


def test_app_runs_on_onnx_backend(onnx_predictor, test_image_path):
    from app import create_app
    c = create_app(predictor=onnx_predictor).test_client()
    assert c.get("/health").get_json()["device"] == "cpu (onnxruntime)"
    r = c.post("/predict", data={"image": (io.BytesIO(test_image_path.read_bytes()), "a.jpg")},
               content_type="multipart/form-data")
    assert r.status_code == 200 and r.get_json()["status"] in ("ok", "uncertain")


def test_server_requirements_have_no_heavy_packages():
    lines = (ROOT / "requirements-render.txt").read_text().lower().splitlines()
    reqs = "\n".join(l.split("#")[0] for l in lines)  # package lines only, not comments
    for heavy in ("torch", "opencv", "scikit", "matplotlib"):
        assert heavy not in reqs
    assert "onnxruntime" in reqs
