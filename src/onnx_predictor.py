"""Lightweight inference with ONNX Runtime (no PyTorch). Same decision policy and output
format as src/predictor.py, so the Flask app can use either backend.

Pre-processing reproduces torchvision's eval transform exactly:
Resize(shorter side, bilinear, antialias) -> CenterCrop -> ToTensor -> Normalize(ImageNet).
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
RESIZE_RATIO = 256 / 224


class ModelNotAvailable(RuntimeError):
    pass


def preprocess(image: Image.Image, size: int) -> np.ndarray:
    """Same as torchvision Resize(round(size*256/224)) + CenterCrop(size) + Normalize."""
    image = image.convert("RGB")
    short = round(size * RESIZE_RATIO)
    w, h = image.size
    if w <= h:
        nw, nh = short, int(short * h / w)
    else:
        nw, nh = int(short * w / h), short
    image = image.resize((nw, nh), Image.BILINEAR)
    top = int(round((nh - size) / 2.0))
    left = int(round((nw - size) / 2.0))
    image = image.crop((left, top, left + size, top + size))
    x = np.asarray(image, dtype=np.float32).transpose(2, 0, 1) / 255.0
    return ((x - MEAN) / STD)[None].astype(np.float32)


class OnnxPredictor:
    def __init__(self, models_dir: Path = MODELS, threads: int | None = None):
        import onnxruntime as ort

        self.models_dir = Path(models_dir)
        required = ["classifier.onnx", "domain_gate.onnx", "domain_bank.npy", "onnx_meta.json",
                    "class_names.json", "calibration.json"]
        missing = [f for f in required if not (self.models_dir / f).exists()]
        if missing:
            raise ModelNotAvailable(f"Missing model files: {', '.join(missing)}")
        opts = ort.SessionOptions()
        n = threads or int(os.environ.get("KHETI_THREADS", "1"))
        opts.intra_op_num_threads = n
        opts.inter_op_num_threads = 1
        opts.enable_cpu_mem_arena = False  # lower resident memory on small instances
        prov = ["CPUExecutionProvider"]
        self.clf = ort.InferenceSession(str(self.models_dir / "classifier.onnx"), opts, providers=prov)
        self.gate = ort.InferenceSession(str(self.models_dir / "domain_gate.onnx"), opts, providers=prov)
        self.bank = np.load(self.models_dir / "domain_bank.npy").astype(np.float32)
        meta = json.loads((self.models_dir / "onnx_meta.json").read_text(encoding="utf-8"))
        self.size, self.gate_size = int(meta["classifier_size"]), int(meta["gate_size"])
        self.classes = json.loads((self.models_dir / "class_names.json").read_text(encoding="utf-8"))
        calib = json.loads((self.models_dir / "calibration.json").read_text(encoding="utf-8"))
        self.conf_threshold = float(calib["confidence_threshold"])
        self.gate_threshold = float(calib["domain_gate"]["threshold"])
        self.gate_k = int(calib["domain_gate"]["k"])
        self.device = "cpu (onnxruntime)"
        self._lock = threading.Lock()

    def predict(self, image: Image.Image, top_k: int = 3) -> dict:
        x = preprocess(image, self.size)
        xg = x if self.size == self.gate_size else preprocess(image, self.gate_size)
        with self._lock:
            logits = self.clf.run(None, {"image": x})[0][0]
            feat = self.gate.run(None, {"image": xg})[0][0]
        e = np.exp(logits - logits.max())
        probs = e / e.sum()
        feat = feat / max(np.linalg.norm(feat), 1e-12)
        sims = self.bank @ feat
        similarity = float(np.sort(sims)[-self.gate_k:].mean())
        idx = np.argsort(-probs)[:min(top_k, len(self.classes))]
        top = [{**self.classes[int(i)], "confidence": float(probs[i])} for i in idx]
        in_domain = similarity >= self.gate_threshold
        confident = top[0]["confidence"] >= self.conf_threshold
        reason = None if in_domain and confident else (
            "not_similar_to_supported_leaves" if not in_domain else "low_confidence")
        return {
            "status": "ok" if reason is None else "uncertain",
            "reason": reason,
            "prediction": top[0] if reason is None else None,
            "top_predictions": top,
            "confidence": top[0]["confidence"],
            "domain_similarity": similarity,
            "thresholds": {"confidence": self.conf_threshold, "domain_similarity": self.gate_threshold},
        }
