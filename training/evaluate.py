"""
Kheti Check - model evaluation on the independent official PlantDoc test set.

Produces (in reports/):
  metrics.json, classification_report.txt, classification_report.csv,
  confusion_matrix.png, confusion_matrix.csv, per_class_metrics.csv,
  test_predictions.csv, negative_image_results.csv, external_leaf_results.csv,
  evaluation_report.md

The test set is used here ONLY for reporting. Thresholds come from
models/calibration.json, which was produced from validation data.

Usage: python training/evaluate.py
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, precision_recall_fscore_support)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.image_validation import ValidationError, validate_image_bytes  # noqa: E402
from src.model import get_device  # noqa: E402
from src.predictor import Predictor  # noqa: E402

DATASET = ROOT / "dataset" / "PlantDoc-Dataset"
REPORTS = ROOT / "reports"
TESTDATA = ROOT / "tests" / "data"
LOW_DATA_TEST = 10   # fewer test images than this -> per-class metrics are unstable
LOW_DATA_TRAIN = 50  # fewer training images than this -> limited reliability


def run(pred: Predictor, path: Path, filename: str | None = None) -> dict:
    """Full production pipeline for one file: validation -> model -> policy."""
    raw = path.read_bytes()
    try:
        img = validate_image_bytes(raw, filename or path.name).image
    except ValidationError as e:
        return {"status": "rejected_validation", "reason": e.code, "top_predictions": [{"class_name": ""}],
                "confidence": 0.0, "domain_similarity": 0.0}
    return pred.predict(img)


def raw_predict(pred: Predictor, path: Path) -> dict:
    """Model-only prediction (no upload validation) for test-set metrics."""
    with Image.open(path) as im:
        img = ImageOps.exif_transpose(im).convert("RGB")
    return pred.predict(img)


def main() -> None:
    device = get_device().type
    pred = Predictor(device=device)
    classes = [c["class_name"] for c in pred.classes]
    c2i = {c: i for i, c in enumerate(classes)}
    with (ROOT / "dataset" / "manifest.csv").open(encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))
    test_rows = [r for r in manifest if r["partition"] == "test"]
    train_counts = Counter(r["class_name"] for r in manifest if r["partition"] == "train")

    # ---------------------------------------------------------- official test set
    y_true, y_pred, conf, sim, status, clean, val_rej, out_rows = [], [], [], [], [], [], [], []
    for r in test_rows:
        p = raw_predict(pred, DATASET / r["local_path"])
        try:
            validate_image_bytes((DATASET / r["local_path"]).read_bytes(), "x.jpg")
            vr = ""
        except ValidationError as e:
            vr = e.code
        top = p["top_predictions"][0]
        y_true.append(c2i[r["class_name"]])
        y_pred.append(c2i[top["class_name"]])
        conf.append(p["confidence"])
        sim.append(p["domain_similarity"])
        status.append(p["status"] if not vr else "rejected_validation")
        clean.append(r["clean_test"] == "True")
        val_rej.append(vr)
        out_rows.append({"repo_path": r["repo_path"], "true": r["class_name"], "predicted": top["class_name"],
                         "confidence": round(p["confidence"], 4), "domain_similarity": round(p["domain_similarity"], 4),
                         "policy_status": status[-1], "policy_reason": vr or p["reason"] or "",
                         "correct": top["class_name"] == r["class_name"], "clean_test": clean[-1]})
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    conf, sim, clean = np.array(conf), np.array(sim), np.array(clean)
    accepted = np.array([s == "ok" for s in status])

    def summary(mask):
        yt, yp = y_true[mask], y_pred[mask]
        acc_mask = mask & accepted
        return {"n": int(mask.sum()), "accuracy": float(accuracy_score(yt, yp)),
                "macro_f1": float(f1_score(yt, yp, average="macro", labels=range(len(classes)), zero_division=0)),
                "weighted_f1": float(f1_score(yt, yp, average="weighted", zero_division=0)),
                "macro_precision": float(precision_recall_fscore_support(yt, yp, average="macro", zero_division=0)[0]),
                "macro_recall": float(precision_recall_fscore_support(yt, yp, average="macro", zero_division=0)[1]),
                "policy_coverage": float(acc_mask.sum() / mask.sum()),
                "policy_selective_accuracy": float((y_true[acc_mask] == y_pred[acc_mask]).mean()) if acc_mask.any() else None,
                "top3_accuracy": None}

    full = summary(np.ones(len(y_true), bool))
    clean_s = summary(clean)
    top3 = [r["true"] in [t["class_name"] for t in raw_predict(pred, DATASET / m["local_path"])["top_predictions"]]
            for r, m in zip(out_rows, test_rows)]
    full["top3_accuracy"] = float(np.mean(top3))
    clean_s["top3_accuracy"] = float(np.mean(np.array(top3)[clean]))

    REPORTS.mkdir(exist_ok=True)
    rep_txt = classification_report(y_true, y_pred, labels=range(len(classes)), target_names=classes,
                                    digits=3, zero_division=0)
    (REPORTS / "classification_report.txt").write_text(
        "Official PlantDoc test set (no rejection, top-1 prediction)\n\n" + rep_txt, encoding="utf-8")
    rep = classification_report(y_true, y_pred, labels=range(len(classes)), target_names=classes,
                                output_dict=True, zero_division=0)
    with (REPORTS / "classification_report.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "precision", "recall", "f1_score", "support"])
        for k, v in rep.items():
            if isinstance(v, dict):
                w.writerow([k, f"{v['precision']:.4f}", f"{v['recall']:.4f}", f"{v['f1-score']:.4f}", int(v["support"])])
    with (REPORTS / "test_predictions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)

    cm = confusion_matrix(y_true, y_pred, labels=range(len(classes)))
    with (REPORTS / "confusion_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["true \\ predicted"] + classes)
        for c, row in zip(classes, cm):
            w.writerow([c] + list(row))
    plot_cm(cm, classes)

    # per-class table with reliability flags
    per_class = []
    p_, r_, f_, s_ = precision_recall_fscore_support(y_true, y_pred, labels=range(len(classes)), zero_division=0)
    for i, c in enumerate(classes):
        m = y_true == i
        acc_m = m & accepted
        per_class.append({"class": c, "train_images": train_counts[c], "test_images": int(s_[i]),
                          "precision": float(p_[i]), "recall": float(r_[i]), "f1": float(f_[i]),
                          "policy_coverage": float(acc_m.sum() / max(1, m.sum())),
                          "reliability": reliability(train_counts[c], int(s_[i]), float(f_[i]))})
    with (REPORTS / "per_class_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(per_class[0]))
        w.writeheader()
        w.writerows(per_class)

    # ------------------------------------------------- negatives / external leaves
    neg = eval_folder(pred, TESTDATA / "negatives")
    ext = eval_folder(pred, TESTDATA / "external_leaves")
    neg_rej = sum(r["policy_status"] != "ok" for r in neg) / max(1, len(neg))
    ext_ok = [r for r in ext if r["policy_status"] == "ok"]

    confusions = sorted(((cm[i, j], classes[i], classes[j]) for i in range(len(classes))
                         for j in range(len(classes)) if i != j and cm[i, j] > 0), reverse=True)[:10]
    metrics = {"official_test": full, "clean_test": clean_s,
               "thresholds": {"confidence": pred.conf_threshold, "domain_similarity": pred.gate_threshold},
               "upload_validation_rejections_on_test": int(sum(bool(v) for v in val_rej)),
               "negatives": {"n": len(neg), "rejected_fraction": neg_rej,
                             "rejected_by_gate": sum(r["policy_reason"] == "not_similar_to_supported_leaves" for r in neg),
                             "rejected_by_confidence": sum(r["policy_reason"] == "low_confidence" for r in neg),
                             "rejected_by_validation": sum(r["policy_status"] == "rejected_validation" for r in neg)},
               "external_leaves": {"n": len(ext), "answered": len(ext_ok),
                                   "answered_correct": sum(r["correct"] == "True" for r in ext_ok)},
               "per_class": per_class}
    (REPORTS / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    write_report(metrics, per_class, confusions, neg, ext)
    print(json.dumps({k: metrics[k] for k in ("official_test", "clean_test", "negatives", "external_leaves")}, indent=1))


def reliability(n_train: int, n_test: int, f1: float) -> str:
    notes = []
    if n_train < LOW_DATA_TRAIN:
        notes.append("few training images")
    if n_test < LOW_DATA_TEST:
        notes.append("very small test set - metric unstable")
    if f1 < 0.5:
        notes.append("poor test performance")
    return "; ".join(notes) or "ok"


def eval_folder(pred: Predictor, folder: Path) -> list[dict]:
    if not (folder / "sources.csv").exists():
        return []
    with (folder / "sources.csv").open(encoding="utf-8") as f:
        src = list(csv.DictReader(f))
    rows = []
    for s in src:
        p = run(pred, folder / s["file"])
        top = p["top_predictions"][0]["class_name"]
        rows.append({"file": s["file"], "label": s["label"], "policy_status": p["status"],
                     "policy_reason": p.get("reason") or "", "top_class": top,
                     "confidence": round(p["confidence"], 4), "domain_similarity": round(p["domain_similarity"], 4),
                     "correct": str(top == s["label"]), "source": s["page"], "licence": s["licence"]})
    name = "negative_image_results.csv" if folder.name == "negatives" else "external_leaf_results.csv"
    with (REPORTS / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def plot_cm(cm: np.ndarray, classes: list[str]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    norm = cm / np.maximum(cm.sum(1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(14, 12), dpi=110)
    im = ax.imshow(norm, cmap="Greens", vmin=0, vmax=1)
    ax.set_xticks(range(len(classes)), classes, rotation=75, ha="right", fontsize=8)
    ax.set_yticks(range(len(classes)), classes, fontsize=8)
    for i in range(len(classes)):
        for j in range(len(classes)):
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7,
                        color="white" if norm[i, j] > 0.55 else "#1b1b1b")
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class")
    ax.set_title("Confusion matrix - official PlantDoc test set (counts; colour = row-normalised recall)")
    fig.colorbar(im, ax=ax, fraction=0.03)
    fig.tight_layout()
    fig.savefig(REPORTS / "confusion_matrix.png")
    plt.close(fig)


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def write_report(m, per_class, confusions, neg, ext) -> None:
    calib = json.loads((ROOT / "models" / "calibration.json").read_text(encoding="utf-8"))
    hist = list(csv.DictReader((REPORTS / "training_history.csv").open(encoding="utf-8")))
    best = max(hist, key=lambda h: float(h["val_macro_f1"]))
    o, c = m["official_test"], m["clean_test"]
    L = ["# Kheti Check - Model Evaluation Report", "",
         "Model: EfficientNet-B0 (ImageNet pretrained, fine-tuned on PlantDoc). "
         f"Best epoch {best['epoch']} of {len(hist)} (early stopping on validation macro-F1).", "",
         "All numbers below were measured on data that was never used for training, augmentation, "
         "hyper-parameter tuning or threshold selection.", "",
         "## Headline results", "",
         "| Metric | Official test set | Leakage-clean test subset |", "|---|---|---|",
         f"| Images | {o['n']} | {c['n']} |",
         f"| Top-1 accuracy | {pct(o['accuracy'])} | {pct(c['accuracy'])} |",
         f"| Top-3 accuracy | {pct(o['top3_accuracy'])} | {pct(c['top3_accuracy'])} |",
         f"| Macro F1 | {o['macro_f1']:.3f} | {c['macro_f1']:.3f} |",
         f"| Weighted F1 | {o['weighted_f1']:.3f} | {c['weighted_f1']:.3f} |",
         f"| Macro precision / recall | {o['macro_precision']:.3f} / {o['macro_recall']:.3f} | {c['macro_precision']:.3f} / {c['macro_recall']:.3f} |",
         f"| Answered by the app (not 'uncertain') | {pct(o['policy_coverage'])} | {pct(c['policy_coverage'])} |",
         f"| Accuracy on answered images | {pct(o['policy_selective_accuracy'])} | {pct(c['policy_selective_accuracy'])} |",
         "",
         f"Validation (used for model selection): accuracy {pct(float(best['val_acc']))}, macro F1 {float(best['val_macro_f1']):.3f}.", "",
         "**Leakage note.** 15 official test images have an exact or near duplicate in the official training folder. "
         "Those training copies were removed before training, so the model never saw them; the 'clean' subset "
         "additionally drops those 15 test images. See `dataset_issues.md`.", "",
         "## Prediction policy (uncertainty handling)", "",
         f"- Confidence threshold: **{m['thresholds']['confidence']:.2f}** (smallest threshold whose accepted validation "
         f"predictions reached {pct(calib['target_selective_accuracy'])} accuracy; validation coverage "
         f"{pct(calib['val_coverage_at_threshold'])}).",
         f"- Domain gate threshold: **{m['thresholds']['domain_similarity']:.3f}** mean cosine similarity of ImageNet "
         f"EfficientNet-B0 features to the {calib['domain_gate']['k']} nearest training photographs "
         f"({calib['domain_gate']['val_percentile']}th percentile of validation photos, i.e. ~{100 - calib['domain_gate']['val_percentile']:.1f}% of genuine leaf photos pass).",
         f"- Upload validation rejected {m['upload_validation_rejections_on_test']} official test images.",
         "- If either check fails the app shows: *\"Unable to identify this image reliably. Please upload a clear "
         "photograph of a supported crop leaf.\"* and gives no disease advice.", "",
         "## Unrelated (non-leaf) images", "",
         f"{m['negatives']['n']} evaluation-only photos from Wikimedia Commons (lakes, rivers, roads, streets, buildings, "
         "houses, dogs, cats, cows, birds, people, cars, food, sky, beach, mountains, lawns, forests, flowers, laptops).", "",
         f"- Rejected (not diagnosed): **{pct(m['negatives']['rejected_fraction'])}** "
         f"(domain gate {m['negatives']['rejected_by_gate']}, low confidence {m['negatives']['rejected_by_confidence']}, "
         f"upload validation {m['negatives']['rejected_by_validation']})", ""]
    wrong = [r for r in neg if r["policy_status"] == "ok"]
    if wrong:
        L += ["Unrelated images that were still given a diagnosis (failures):", "",
              "| File | Category | Predicted | Confidence | Similarity |", "|---|---|---|---|---|"]
        L += [f"| {r['file']} | {r['label']} | {r['top_class']} | {r['confidence']:.2f} | {r['domain_similarity']:.3f} |" for r in wrong]
        L.append("")
    L += ["**Limitation:** PlantDoc contains no negative examples, so this rejection cannot be guaranteed. Plant-like "
          "scenes (lawns, forests, flowers, foliage of unsupported crops) are the most likely to slip through.", "",
          "## New leaf photos from outside PlantDoc", "",
          f"{m['external_leaves']['n']} Wikimedia Commons images retrieved by disease name (some are close-ups, "
          "microscope images or whole plants rather than single leaves). Answered: "
          f"{m['external_leaves']['answered']}, of which correct: {m['external_leaves']['answered_correct']}. "
          "Details: `external_leaf_results.csv`. This is a small qualitative check, not a benchmark.", "",
          "## Per-class results (official test set)", "",
          "| Class | Train imgs | Test imgs | Precision | Recall | F1 | Answered | Reliability |",
          "|---|---|---|---|---|---|---|---|"]
    for p in sorted(per_class, key=lambda p: p["f1"]):
        L.append(f"| {p['class']} | {p['train_images']} | {p['test_images']} | {p['precision']:.2f} | "
                 f"{p['recall']:.2f} | {p['f1']:.2f} | {pct(p['policy_coverage'])} | {p['reliability']} |")
    L += ["", "Rows are sorted from worst to best F1. Every PlantDoc test class has at most 12 images, so a single "
          "image changes per-class recall by 8-25 percentage points - treat per-class numbers as indicative only.", "",
          "## Most frequent confusions", "", "| True | Predicted as | Count |", "|---|---|---|"]
    L += [f"| {t} | {p} | {n} |" for n, t, p in confusions]
    L += ["", "## Files", "",
          "- `accuracy_curve.png`, `loss_curve.png`, `training_history.csv` - training curves",
          "- `confusion_matrix.png`, `confusion_matrix.csv`",
          "- `classification_report.txt`, `classification_report.csv`, `per_class_metrics.csv`",
          "- `test_predictions.csv` - every official test image with prediction and policy decision",
          "- `negative_image_results.csv`, `external_leaf_results.csv`",
          "- `metrics.json` - machine-readable summary"]
    (REPORTS / "evaluation_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
