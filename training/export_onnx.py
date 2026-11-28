"""
Export the trained models to ONNX for lightweight deployment (no PyTorch needed at runtime).

Creates in models/:
  classifier.onnx      fine-tuned EfficientNet-B0 disease classifier (logits)
  domain_gate.onnx     frozen ImageNet EfficientNet-B0 feature extractor (1280-d)
  domain_bank.npy      L2-normalised training-photo features used by the domain gate
  onnx_meta.json       input sizes

Then checks that ONNX outputs match PyTorch on the official test images.

Usage: python training/export_onnx.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.model import build_classifier, build_domain_backbone  # noqa: E402

MODELS = ROOT / "models"


def export(net: torch.nn.Module, size: int, path: Path, out_name: str) -> None:
    net.eval()
    dummy = torch.randn(1, 3, size, size)
    torch.onnx.export(net, dummy, str(path), input_names=["image"], output_names=[out_name],
                      dynamic_axes={"image": {0: "batch"}, out_name: {0: "batch"}},
                      opset_version=17, dynamo=False)
    print(f"wrote {path.name} ({path.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    ckpt = torch.load(MODELS / "best_model.pth", map_location="cpu", weights_only=False)
    size = int(ckpt.get("image_size", 224))
    clf = build_classifier(len(ckpt["classes"]), pretrained=False)
    clf.load_state_dict(ckpt["state_dict"])
    gate = build_domain_backbone(pretrained=False)
    gate.load_state_dict(torch.load(MODELS / "domain_gate.pth", map_location="cpu"))

    export(clf, size, MODELS / "classifier.onnx", "logits")
    export(gate, 224, MODELS / "domain_gate.onnx", "features")
    bank = torch.load(MODELS / "domain_bank.pt", map_location="cpu").float().numpy().astype(np.float16)
    np.save(MODELS / "domain_bank.npy", bank)
    (MODELS / "onnx_meta.json").write_text(json.dumps({"classifier_size": size, "gate_size": 224}, indent=2))

    verify()


def verify() -> None:
    """Compare full ONNX predictor against the PyTorch predictor on the official test set."""
    from PIL import Image, ImageOps

    from src.onnx_predictor import OnnxPredictor
    from src.predictor import Predictor

    tp, op = Predictor(MODELS), OnnxPredictor(MODELS)
    with (ROOT / "dataset" / "manifest.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["partition"] == "test"]
    same_top, same_status, max_conf, max_sim = 0, 0, 0.0, 0.0
    for r in rows:
        with Image.open(ROOT / "dataset" / "PlantDoc-Dataset" / r["local_path"]) as im:
            img = ImageOps.exif_transpose(im).convert("RGB")
        a, b = tp.predict(img), op.predict(img)
        same_top += a["top_predictions"][0]["class_name"] == b["top_predictions"][0]["class_name"]
        same_status += a["status"] == b["status"]
        max_conf = max(max_conf, abs(a["confidence"] - b["confidence"]))
        max_sim = max(max_sim, abs(a["domain_similarity"] - b["domain_similarity"]))
    n = len(rows)
    report = {"images": n, "same_top1": same_top, "same_policy_status": same_status,
              "max_confidence_diff": max_conf, "max_similarity_diff": max_sim}
    (ROOT / "reports" / "onnx_parity.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
