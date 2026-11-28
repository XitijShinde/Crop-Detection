"""Confidence-based rejection and the unrelated-image (domain) gate."""
import csv

import pytest
from PIL import Image

from conftest import DATASET, NEGATIVES


@pytest.fixture()
def restore_thresholds(predictor):
    saved = (predictor.conf_threshold, predictor.gate_threshold)
    yield predictor
    predictor.conf_threshold, predictor.gate_threshold = saved


def test_confidence_threshold_forces_uncertain(restore_thresholds, test_image_path):
    p = restore_thresholds
    img = Image.open(test_image_path)
    p.gate_threshold = -1.0
    p.conf_threshold = 1.01  # impossible to reach
    r = p.predict(img)
    assert r["status"] == "uncertain" and r["reason"] == "low_confidence" and r["prediction"] is None
    p.conf_threshold = 0.0
    r = p.predict(img)
    assert r["status"] == "ok" and r["prediction"]["class_name"]


def test_domain_gate_reason(restore_thresholds, test_image_path):
    p = restore_thresholds
    p.gate_threshold = 2.0  # cosine similarity can never exceed 1
    r = p.predict(Image.open(test_image_path))
    assert r["status"] == "uncertain" and r["reason"] == "not_similar_to_supported_leaves"


def test_thresholds_come_from_validation_calibration():
    import json
    from conftest import MODELS
    calib = json.loads((MODELS / "calibration.json").read_text(encoding="utf-8"))
    assert calib["selected_on"] == "validation partition only"


@pytest.mark.skipif(not (NEGATIVES / "sources.csv").exists(), reason="negative images not downloaded")
def test_unrelated_images_are_rejected(predictor):
    with (NEGATIVES / "sources.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_label = {}
    for r in rows:
        by_label.setdefault(r["label"], r)
    checked = 0
    for label in ("lake", "road", "building", "dog", "cat", "car", "person"):
        if label in by_label:
            res = predictor.predict(Image.open(NEGATIVES / by_label[label]["file"]))
            assert res["status"] == "uncertain", f"{label} image was diagnosed as {res['top_predictions'][0]['class_name']}"
            checked += 1
    assert checked >= 4


def test_most_clean_test_leaves_pass_gate(predictor, manifest):
    rows = [r for r in manifest if r["clean_test"] == "True"][:40]
    passed = sum(predictor.predict(Image.open(DATASET / r["local_path"]))["domain_similarity"] >= predictor.gate_threshold
                 for r in rows)
    assert passed / len(rows) >= 0.85
