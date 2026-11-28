"""Inference with a conservative prediction policy.

Decision policy (both checks must pass, otherwise the result is "uncertain"):
  1. Domain gate - the photo must resemble the PlantDoc training photographs in a
     general-purpose ImageNet feature space (kNN cosine similarity >= threshold
     selected on validation data). This rejects many unrelated scenes, but it is
     not a guarantee: PlantDoc contains no negative (non-leaf) examples.
  2. Confidence - the classifier's top softmax probability must be >= the threshold
     selected on validation data.
The ML model is the only authority for the crop/disease prediction.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

import torch
from PIL import Image
from torch import nn

from src.model import build_classifier, build_domain_backbone, eval_transform

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"


class ModelNotAvailable(RuntimeError):
    pass


class Predictor:
    def __init__(self, models_dir: Path = MODELS, device: str | None = None):
        self.models_dir = Path(models_dir)
        self.device = torch.device(device or "cpu")
        required = ["best_model.pth", "class_names.json", "calibration.json", "domain_gate.pth", "domain_bank.pt"]
        missing = [f for f in required if not (self.models_dir / f).exists()]
        if missing:
            raise ModelNotAvailable(f"Missing model files: {', '.join(missing)}")
        torch.set_num_threads(max(1, min(4, torch.get_num_threads())))

        self.classes = json.loads((self.models_dir / "class_names.json").read_text(encoding="utf-8"))
        ckpt = torch.load(self.models_dir / "best_model.pth", map_location=self.device, weights_only=False)
        if [c["class_name"] for c in self.classes] != ckpt["classes"]:
            raise ModelNotAvailable("class_names.json does not match the model checkpoint")
        self.net = build_classifier(len(self.classes), pretrained=False)
        self.net.load_state_dict(ckpt["state_dict"])
        self.net.eval().to(self.device)

        self.gate = build_domain_backbone(pretrained=False)
        self.gate.load_state_dict(torch.load(self.models_dir / "domain_gate.pth", map_location=self.device))
        self.gate.eval().to(self.device)
        self.bank = torch.load(self.models_dir / "domain_bank.pt", map_location=self.device).float()

        calib = json.loads((self.models_dir / "calibration.json").read_text(encoding="utf-8"))
        self.conf_threshold = float(calib["confidence_threshold"])
        self.gate_threshold = float(calib["domain_gate"]["threshold"])
        self.gate_k = int(calib["domain_gate"]["k"])
        self.image_size = int(ckpt.get("image_size", 224))
        self.transform = eval_transform(self.image_size)
        self.gate_transform = eval_transform()
        self._lock = threading.Lock()

    @torch.no_grad()
    def predict(self, image: Image.Image, top_k: int = 3) -> dict:
        image = image.convert("RGB")
        x = self.transform(image).unsqueeze(0).to(self.device)
        xg = x if self.image_size == 224 else self.gate_transform(image).unsqueeze(0).to(self.device)
        with self._lock:
            probs = torch.softmax(self.net(x), dim=1)[0]
            feat = nn.functional.normalize(self.gate(xg), dim=1)
        similarity = float((feat @ self.bank.T).topk(self.gate_k, dim=1).values.mean())
        conf, idx = probs.topk(min(top_k, len(self.classes)))
        top = [{**self.classes[i], "confidence": float(c)} for c, i in zip(conf.tolist(), idx.tolist())]
        in_domain = similarity >= self.gate_threshold
        confident = top[0]["confidence"] >= self.conf_threshold
        if not in_domain:
            reason = "not_similar_to_supported_leaves"
        elif not confident:
            reason = "low_confidence"
        else:
            reason = None
        return {
            "status": "ok" if reason is None else "uncertain",
            "reason": reason,
            "prediction": top[0] if reason is None else None,
            "top_predictions": top,
            "confidence": top[0]["confidence"],
            "domain_similarity": similarity,
            "thresholds": {"confidence": self.conf_threshold, "domain_similarity": self.gate_threshold},
        }
