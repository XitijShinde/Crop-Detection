"""Flask application: startup, routes, prediction API and the full upload flow."""
import csv
import io

import pytest
from PIL import Image

from conftest import NEGATIVES, ROOT, jpeg_bytes


def upload(client, raw, name="leaf.jpg"):
    return client.post("/predict", data={"image": (io.BytesIO(raw), name)}, content_type="multipart/form-data")


def test_pages_render(client):
    for path in ("/", "/about"):
        r = client.get(path)
        assert r.status_code == 200
        html = r.get_data(as_text=True)
        assert "Kheti" in html and 'id="langSelect"' in html and "PlantDoc" in html
    home = client.get("/").get_data(as_text=True)
    assert 'id="dropzone"' in home and 'id="resultPanel"' in home
    assert "Potato" in home and "Tomato" in home  # supported crops come from the model classes
    assert "spider mites" not in home.lower()      # unsupported class is not advertised


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.get_json()
    assert body["model_loaded"] is True and body["num_classes"] == 27


def test_predict_requires_file(client):
    r = client.post("/predict", data={}, content_type="multipart/form-data")
    assert r.status_code == 400 and r.get_json()["error_code"] == "err_no_file"


def test_predict_rejects_bad_extension(client, textured_image):
    r = upload(client, jpeg_bytes(textured_image), "leaf.exe")
    assert r.status_code == 400 and r.get_json()["error_code"] == "err_unsupported_format"


def test_predict_rejects_corrupted(client):
    r = upload(client, b"\xff\xd8\xff\xe0 definitely not a full jpeg", "leaf.jpg")
    assert r.status_code == 400 and r.get_json()["error_code"] == "err_corrupted"


def test_predict_rejects_blank(client):
    r = upload(client, jpeg_bytes(Image.new("RGB", (400, 400), "white")))
    assert r.get_json()["error_code"] == "err_blank"


def test_errors_do_not_leak_internals(client):
    body = upload(client, b"garbage", "x.jpg").get_data(as_text=True)
    assert "Traceback" not in body and "\\" not in body and str(ROOT) not in body


def test_full_flow_confident_prediction(client, manifest):
    """Upload -> validate -> model -> prediction -> disease info (3 languages)."""
    with (ROOT / "reports" / "test_predictions.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["policy_status"] == "ok" and r["correct"] == "True"]
    assert rows, "no confidently-correct test predictions found"
    local = {m["repo_path"]: m["local_path"] for m in manifest}
    row = rows[0]
    raw = (ROOT / "dataset" / "PlantDoc-Dataset" / local[row["repo_path"]]).read_bytes()
    r = upload(client, raw, "photo.jpg")
    assert r.status_code == 200
    body = r.get_json()
    assert body["status"] == "ok"
    assert body["class_name"] == row["true"]
    assert 0 < body["confidence"] <= 1
    for lang in ("en", "hi", "mr"):
        info = body["info"][lang]
        assert info["available"] and info["crop"] and info["condition"] and info["prevention"]
    assert body["info"]["hi"]["description"] != body["info"]["en"]["description"]


@pytest.mark.skipif(not (NEGATIVES / "sources.csv").exists(), reason="negative images not downloaded")
def test_full_flow_unrelated_image_is_uncertain(client):
    with (NEGATIVES / "sources.csv").open(encoding="utf-8") as f:
        lake = next(r for r in csv.DictReader(f) if r["label"] == "lake")
    r = upload(client, (NEGATIVES / lake["file"]).read_bytes(), "lake.jpg")
    body = r.get_json()
    assert r.status_code == 200 and body["status"] == "uncertain"
    assert "info" not in body and "class_name" not in body  # no diagnosis, no disease advice


def test_app_starts_without_model(tmp_path):
    from app import create_app
    a = create_app(models_dir=tmp_path)  # empty folder: model missing
    c = a.test_client()
    assert c.get("/").status_code == 200
    assert c.get("/health").status_code == 503
    r = c.post("/predict", data={"image": (io.BytesIO(b"x"), "a.jpg")}, content_type="multipart/form-data")
    assert r.status_code == 503 and r.get_json()["error_code"] == "err_model_unavailable"


def test_too_large_upload(client):
    r = upload(client, b"0" * (11 * 1024 * 1024), "big.jpg")
    assert r.status_code == 413 and r.get_json()["error_code"] == "err_file_too_large"
