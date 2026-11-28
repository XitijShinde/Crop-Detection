"""Kheti Check - Flask web application.

Routes
  GET  /         home page (upload, results, supported crops)
  GET  /about    about page
  POST /predict  validate an uploaded image, run the model, return JSON
  GET  /health   backend / model status
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.disease_information import LANGUAGES, all_languages, load_kb, load_translations  # noqa: E402
from src.treatment import treatment_all_languages  # noqa: E402
from src.image_validation import MAX_FILE_BYTES, ValidationError, allowed_extension, validate_image_bytes  # noqa: E402

log = logging.getLogger("kheticheck")
LOW_TRAIN_IMAGES = 50


def _load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def load_predictor(models_dir: Path):
    """KHETI_BACKEND = onnx | torch | auto (default).
    auto: ONNX Runtime when the exported .onnx models and onnxruntime are available
    (lighter: no PyTorch needed, fits small servers), otherwise PyTorch."""
    backend = os.environ.get("KHETI_BACKEND", "auto").lower()
    if backend in ("auto", "onnx"):
        try:
            from src.onnx_predictor import OnnxPredictor
            p = OnnxPredictor(models_dir)
            log.info("Model backend: ONNX Runtime")
            return p
        except Exception as exc:
            if backend == "onnx":
                raise
            log.info("ONNX backend unavailable (%s); using PyTorch", exc)
    from src.predictor import Predictor
    log.info("Model backend: PyTorch")
    return Predictor(models_dir)


def create_app(models_dir: Path | None = None, predictor=None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_BYTES + 512 * 1024  # file limit + form overhead
    app.config["JSON_AS_ASCII"] = False
    models_dir = Path(models_dir or ROOT / "models")

    state = {"predictor": predictor, "error": None}
    if predictor is None:
        try:
            state["predictor"] = load_predictor(models_dir)
        except Exception as exc:  # keep the website up and report via /health
            state["error"] = str(exc)
            log.error("Model could not be loaded: %s", exc)

    kb = load_kb()
    translations = {lang: load_translations(lang) for lang in LANGUAGES}
    metrics = _load_json(ROOT / "reports" / "metrics.json", {})
    per_class = {p["class"]: p for p in metrics.get("per_class", [])}
    classes = _load_json(models_dir / "class_names.json", [])

    def supported_crops():
        """Supported classes (from the trained model's class list) grouped by crop."""
        groups: dict[str, dict] = {}
        for c in classes:
            entry = kb["classes"].get(c["class_name"], {})
            crop = entry.get("crop", {"en": c["crop"]})
            g = groups.setdefault(crop["en"], {"crop": crop, "conditions": []})
            pc = per_class.get(c["class_name"], {})
            g["conditions"].append({
                "class_name": c["class_name"], "healthy": c["healthy"],
                "condition": entry.get("condition", {"en": c["condition"]}),
                "limited": pc.get("train_images", 999) < LOW_TRAIN_IMAGES or pc.get("f1", 1) < 0.5,
            })
        for g in groups.values():
            g["conditions"].sort(key=lambda i: (not i["healthy"], i["condition"]["en"]))
        return sorted(groups.values(), key=lambda g: g["crop"]["en"])

    def page_context():
        return {"i18n": translations, "crops": supported_crops(), "n_classes": len(classes),
                "n_crops": len({c["crop"] for c in classes}), "metrics": metrics}

    @app.get("/")
    def index():
        return render_template("index.html", page="home", **page_context())

    @app.get("/about")
    def about():
        return render_template("about.html", page="about", **page_context())

    @app.get("/health")
    def health():
        p = state["predictor"]
        return jsonify({"status": "ok" if p else "degraded", "model_loaded": p is not None,
                        "num_classes": len(p.classes) if p else 0,
                        "device": str(p.device) if p else None}), (200 if p else 503)

    def error(code: str, http: int):
        return jsonify({"status": "error", "error_code": code}), http

    @app.post("/predict")
    def predict():
        p = state["predictor"]
        if p is None:
            return error("err_model_unavailable", 503)
        file = request.files.get("image")
        if file is None or not file.filename:
            return error("err_no_file", 400)
        filename = secure_filename(file.filename) or "upload"
        if not allowed_extension(file.filename):
            return error("err_unsupported_format", 400)
        # The upload is processed entirely in memory and never written to disk.
        raw = file.read(MAX_FILE_BYTES + 1)
        try:
            img = validate_image_bytes(raw, file.filename).image
        except ValidationError as e:
            return error(e.code, 400 if e.code != "err_file_too_large" else 413)
        try:
            result = p.predict(img)
        except Exception:
            log.exception("Inference failed for %s", filename)
            return error("err_server", 500)

        body = {"status": result["status"], "confidence": result["confidence"],
                "thresholds": result["thresholds"]}
        if result["status"] == "ok":
            cls = result["prediction"]["class_name"]
            pc = per_class.get(cls, {})
            body.update({
                "class_name": cls,
                "healthy": result["prediction"]["healthy"],
                "info": all_languages(cls),
                "treatment": treatment_all_languages(cls),
                "low_reliability": pc.get("train_images", 999) < LOW_TRAIN_IMAGES or pc.get("f1", 1) < 0.5,
                "alternatives": [{"class_name": t["class_name"], "confidence": t["confidence"],
                                  "crop": all_languages(t["class_name"])} for t in result["top_predictions"][1:]],
            })
        else:
            body["reason"] = result["reason"]  # no disease-specific information for uncertain results
        return jsonify(body)

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_e):
        return error("err_file_too_large", 413)

    @app.errorhandler(404)
    def not_found(_e):
        if request.path.startswith(("/predict", "/health")):
            return error("err_not_found", 404)
        return render_template("index.html", page="home", **page_context()), 404

    @app.errorhandler(500)
    def server_error(_e):
        return error("err_server", 500)

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    # KHETI_PORT for local use; PORT is set automatically by hosts such as Render.
    port = int(os.environ.get("KHETI_PORT") or os.environ.get("PORT") or "5000")
    # 127.0.0.1 = this computer only (default). Set KHETI_HOST=0.0.0.0 to serve other devices (LAN / server).
    host = os.environ.get("KHETI_HOST", "127.0.0.1")
    application = create_app()
    pid_file = ROOT / ".kheticheck.pid"  # used by STOP.bat
    pid_file.write_text(str(os.getpid()), encoding="ascii")
    if "--open-browser" in sys.argv:
        import threading
        import urllib.request
        import webbrowser

        def _open_when_ready():
            for _ in range(60):
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2)
                    break
                except Exception:
                    time.sleep(1)
            webbrowser.open(f"http://127.0.0.1:{port}")

        threading.Thread(target=_open_when_ready, daemon=True).start()
    try:
        from waitress import serve
        log.info("Kheti Check running at http://%s:%d", host, port)
        serve(application, host=host, port=port, threads=4)
    except ImportError:
        application.run(host=host, port=port, debug=False)
