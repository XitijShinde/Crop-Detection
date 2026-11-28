import json

import torch

from conftest import DATASET, MODELS


def test_model_loads(predictor):
    assert len(predictor.classes) > 0
    assert predictor.device.type == "cpu"
    assert 0 < predictor.conf_threshold < 1
    assert predictor.bank.shape[1] == 1280


def test_class_names_match_checkpoint_and_dataset(manifest):
    names = json.loads((MODELS / "class_names.json").read_text(encoding="utf-8"))
    ckpt = torch.load(MODELS / "best_model.pth", map_location="cpu", weights_only=False)
    assert [c["index"] for c in names] == list(range(len(names)))
    assert [c["class_name"] for c in names] == ckpt["classes"]
    trained = {r["class_name"] for r in manifest if r["partition"] == "train"}
    assert set(ckpt["classes"]) == trained
    for c in ckpt["classes"]:  # every class is a real PlantDoc folder in both splits
        assert (DATASET / "train" / c).is_dir() and (DATASET / "test" / c).is_dir()


def test_unsupported_class_not_in_model():
    names = [c["class_name"] for c in json.loads((MODELS / "class_names.json").read_text(encoding="utf-8"))]
    assert "Tomato two spotted spider mites leaf" not in names


def test_prediction_structure(predictor, test_image_path):
    from PIL import Image
    r = predictor.predict(Image.open(test_image_path))
    assert r["status"] in ("ok", "uncertain")
    probs = [t["confidence"] for t in r["top_predictions"]]
    assert probs == sorted(probs, reverse=True) and 0 <= probs[0] <= 1
    assert (r["prediction"] is None) == (r["status"] == "uncertain")


def test_prediction_is_deterministic(predictor, test_image_path):
    from PIL import Image
    img = Image.open(test_image_path)
    assert predictor.predict(img)["confidence"] == predictor.predict(img)["confidence"]
