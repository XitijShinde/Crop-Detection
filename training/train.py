"""
Kheti Check - Phase 2: transfer-learning training + validation-based calibration.

  * EfficientNet-B0 pretrained on ImageNet, fine-tuned on PlantDoc (train partition).
  * Class-weighted cross-entropy (classes are imbalanced), label smoothing, AdamW,
    cosine learning-rate schedule, mixed precision on CUDA, early stopping on
    validation macro-F1.
  * After training, the uncertainty threshold and the domain-gate threshold are
    selected using the VALIDATION partition only (the official test set is untouched).

Usage:
  python training/train.py                 # train + calibrate
  python training/train.py --calibrate-only
Requires dataset/manifest.csv (run training/prepare_dataset.py first).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps
from sklearn.metrics import f1_score
from torch import nn
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.model import (RESIZE_SIZE, build_classifier, build_domain_backbone,  # noqa: E402
                       eval_transform, get_device, train_transform)

DATASET = ROOT / "dataset" / "PlantDoc-Dataset"
MANIFEST = ROOT / "dataset" / "manifest.csv"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
SEED = 42
CACHE_SIDE = 352  # images are cached in RAM with this shorter side

# Display metadata for each PlantDoc folder name (verified against the dataset folders;
# folders not listed here fall back to an automatically derived name).
CLASS_META = {
    "Apple Scab Leaf": ("Apple", "Scab", False),
    "Apple leaf": ("Apple", "Healthy", True),
    "Apple rust leaf": ("Apple", "Rust", False),
    "Bell_pepper leaf": ("Bell pepper", "Healthy", True),
    "Bell_pepper leaf spot": ("Bell pepper", "Leaf spot", False),
    "Blueberry leaf": ("Blueberry", "Healthy", True),
    "Cherry leaf": ("Cherry", "Healthy", True),
    "Corn Gray leaf spot": ("Corn (maize)", "Gray leaf spot", False),
    "Corn leaf blight": ("Corn (maize)", "Leaf blight", False),
    "Corn rust leaf": ("Corn (maize)", "Rust", False),
    "Peach leaf": ("Peach", "Healthy", True),
    "Potato leaf early blight": ("Potato", "Early blight", False),
    "Potato leaf late blight": ("Potato", "Late blight", False),
    "Raspberry leaf": ("Raspberry", "Healthy", True),
    "Soyabean leaf": ("Soybean", "Healthy", True),
    "Squash Powdery mildew leaf": ("Squash", "Powdery mildew", False),
    "Strawberry leaf": ("Strawberry", "Healthy", True),
    "Tomato Early blight leaf": ("Tomato", "Early blight", False),
    "Tomato Septoria leaf spot": ("Tomato", "Septoria leaf spot", False),
    "Tomato leaf": ("Tomato", "Healthy", True),
    "Tomato leaf bacterial spot": ("Tomato", "Bacterial spot", False),
    "Tomato leaf late blight": ("Tomato", "Late blight", False),
    "Tomato leaf mosaic virus": ("Tomato", "Mosaic virus", False),
    "Tomato leaf yellow virus": ("Tomato", "Yellow leaf curl virus", False),
    "Tomato mold leaf": ("Tomato", "Leaf mold", False),
    "grape leaf": ("Grape", "Healthy", True),
    "grape leaf black rot": ("Grape", "Black rot", False),
}


def seed_everything(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def load_manifest() -> list[dict]:
    with MANIFEST.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_image(local_path: str, side: int = CACHE_SIDE) -> Image.Image:
    with Image.open(DATASET / local_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    s = side / min(w, h)
    if s < 1:
        im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.BICUBIC)
    return im


class CachedDataset(Dataset):
    def __init__(self, rows, class_to_idx, transform):
        self.images = [load_image(r["local_path"]) for r in rows]
        self.labels = [class_to_idx[r["class_name"]] for r in rows]
        self.transform = transform

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        return self.transform(self.images[i]), self.labels[i]


def write_class_names(classes: list[str]) -> None:
    out = []
    for i, c in enumerate(classes):
        crop, disease, healthy = CLASS_META.get(c, (c.split()[0], c, False))
        out.append({"index": i, "class_name": c, "crop": crop, "condition": disease, "healthy": healthy})
    (MODELS / "class_names.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


@torch.no_grad()
def predict(net, loader, device):
    net.eval()
    probs, labels = [], []
    for x, y in loader:
        with torch.autocast(device.type, enabled=device.type == "cuda"):
            logits = net(x.to(device, non_blocking=True))
        probs.append(torch.softmax(logits.float(), 1).cpu())
        labels.append(y)
    return torch.cat(probs).numpy(), torch.cat(labels).numpy()


def train(args) -> None:
    seed_everything()
    device = get_device()
    print(f"Device: {device}" + (f" ({torch.cuda.get_device_name(0)})" if device.type == "cuda" else ""))
    rows = load_manifest()
    tr_rows = [r for r in rows if r["partition"] == "train"]
    va_rows = [r for r in rows if r["partition"] == "val"]
    classes = sorted({r["class_name"] for r in tr_rows}, key=str.lower)
    c2i = {c: i for i, c in enumerate(classes)}
    MODELS.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    write_class_names(classes)
    print(f"{len(classes)} classes, {len(tr_rows)} train, {len(va_rows)} val images. Caching images...")

    t0 = time.time()
    tr_ds = CachedDataset(tr_rows, c2i, train_transform(args.image_size))
    va_ds = CachedDataset(va_rows, c2i, eval_transform(args.image_size))
    print(f"Cached in {time.time() - t0:.0f}s")
    tr_dl = DataLoader(tr_ds, batch_size=args.batch_size, shuffle=True, num_workers=0,
                       pin_memory=device.type == "cuda", drop_last=True)
    va_dl = DataLoader(va_ds, batch_size=64, shuffle=False, num_workers=0)

    counts = np.bincount(tr_ds.labels, minlength=len(classes)).astype(np.float64)
    weights = counts.sum() / (len(classes) * counts)  # inverse-frequency class weights
    criterion = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32, device=device),
                                    label_smoothing=0.1)

    net = build_classifier(len(classes), pretrained=True).to(device)
    head_params = list(net.classifier.parameters())
    backbone_params = list(net.features.parameters())
    opt = torch.optim.AdamW([{"params": backbone_params, "lr": args.lr * 0.25},
                             {"params": head_params, "lr": args.lr}], weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=[args.lr * 0.25, args.lr],
                                                epochs=args.epochs, steps_per_epoch=len(tr_dl),
                                                pct_start=0.1)
    scaler = torch.amp.GradScaler(enabled=device.type == "cuda")

    history, best_f1, best_epoch, bad = [], -1.0, 0, 0
    for epoch in range(1, args.epochs + 1):
        # Warm-up: keep the pretrained backbone frozen for the first epochs so the
        # randomly initialised head does not destroy pretrained features.
        freeze = epoch <= args.freeze_epochs
        for p in backbone_params:
            p.requires_grad_(not freeze)
        net.train()
        t0, tot_loss, correct, seen = time.time(), 0.0, 0, 0
        for x, y in tr_dl:
            x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device.type, enabled=device.type == "cuda"):
                logits = net(x)
                loss = criterion(logits, y)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
            tot_loss += loss.item() * len(y)
            correct += (logits.argmax(1) == y).sum().item()
            seen += len(y)

        probs, labels = predict(net, va_dl, device)
        val_loss = nn.functional.cross_entropy(torch.log(torch.tensor(probs) + 1e-12).float(),
                                               torch.tensor(labels), weight=criterion.weight.cpu()).item()
        val_acc = float((probs.argmax(1) == labels).mean())
        val_f1 = float(f1_score(labels, probs.argmax(1), average="macro"))
        rec = {"epoch": epoch, "train_loss": tot_loss / seen, "train_acc": correct / seen,
               "val_loss": val_loss, "val_acc": val_acc, "val_macro_f1": val_f1}
        history.append(rec)
        improved = val_f1 > best_f1
        if improved:
            best_f1, best_epoch, bad = val_f1, epoch, 0
            torch.save({"state_dict": net.state_dict(), "classes": classes, "arch": "efficientnet_b0", "image_size": args.image_size,
                        "epoch": epoch, "val_macro_f1": val_f1, "val_acc": val_acc},
                       MODELS / "best_model.pth")
        else:
            bad += 1
        print(f"ep {epoch:02d} | train loss {rec['train_loss']:.3f} acc {rec['train_acc']:.3f} | "
              f"val loss {val_loss:.3f} acc {val_acc:.3f} F1 {val_f1:.3f} | {time.time() - t0:.0f}s"
              + (" *" if improved else ""), flush=True)
        if bad >= args.patience:
            print(f"Early stopping at epoch {epoch} (best epoch {best_epoch}, val macro-F1 {best_f1:.3f})")
            break

    with (REPORTS / "training_history.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(history[0]))
        w.writeheader()
        w.writerows(history)
    plot_history(history, best_epoch)
    calibrate()


def plot_history(history, best_epoch) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ep = [h["epoch"] for h in history]
    for key, title, fname in [("acc", "Accuracy", "accuracy_curve.png"), ("loss", "Loss", "loss_curve.png")]:
        fig, ax = plt.subplots(figsize=(7, 4.2), dpi=120)
        ax.plot(ep, [h[f"train_{key}"] for h in history], label=f"Training {key}", color="#2e7d32")
        ax.plot(ep, [h[f"val_{key}"] for h in history], label=f"Validation {key}", color="#f9a825")
        ax.axvline(best_epoch, ls="--", color="#777", lw=1, label=f"Best epoch ({best_epoch})")
        ax.set_xlabel("Epoch")
        ax.set_ylabel(title)
        ax.set_title(f"Training and validation {key}")
        ax.grid(alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(REPORTS / fname)
        plt.close(fig)


# ---------------------------------------------------------------- calibration
@torch.no_grad()
def embed(net, images, device, bs=64) -> torch.Tensor:
    tf = eval_transform()  # gate always uses 224 px ImageNet features
    out = []
    for i in range(0, len(images), bs):
        x = torch.stack([tf(im) for im in images[i:i + bs]]).to(device)
        out.append(nn.functional.normalize(net(x).float(), dim=1).cpu())
    return torch.cat(out)


def knn_similarity(query: torch.Tensor, bank: torch.Tensor, k: int, exclude_self: bool = False):
    sims = query @ bank.T
    if exclude_self:
        sims.fill_diagonal_(-1)
    return sims.topk(k, dim=1).values.mean(1)


def calibrate(target_precision: float = 0.80, gate_percentile: float = 2.5, knn_k: int = 3) -> None:
    """Select the domain-gate and confidence thresholds on the VALIDATION set only."""
    device = get_device()
    rows = load_manifest()
    tr_rows = [r for r in rows if r["partition"] == "train"]
    va_rows = [r for r in rows if r["partition"] == "val"]
    ckpt = torch.load(MODELS / "best_model.pth", map_location=device, weights_only=False)
    classes = ckpt["classes"]
    size = ckpt.get("image_size", 224)
    c2i = {c: i for i, c in enumerate(classes)}

    # 1) Domain gate: ImageNet-feature kNN similarity to the training photographs.
    gate = build_domain_backbone(pretrained=True).to(device)
    tr_imgs = [load_image(r["local_path"], RESIZE_SIZE) for r in tr_rows]
    va_imgs = [load_image(r["local_path"], RESIZE_SIZE) for r in va_rows]
    bank = embed(gate, tr_imgs, device)
    va_sim = knn_similarity(embed(gate, va_imgs, device), bank, knn_k).numpy()
    gate_threshold = float(np.percentile(va_sim, gate_percentile))
    torch.save(gate.state_dict(), MODELS / "domain_gate.pth")
    torch.save(bank.half(), MODELS / "domain_bank.pt")

    # 2) Confidence threshold: smallest max-softmax threshold whose accepted validation
    #    predictions reach the target precision (selective accuracy).
    net = build_classifier(len(classes), pretrained=False).to(device)
    net.load_state_dict(ckpt["state_dict"])
    va_ds = CachedDataset(va_rows, c2i, eval_transform(size))
    probs, labels = predict(net, DataLoader(va_ds, batch_size=64), device)
    conf, pred = probs.max(1), probs.argmax(1)
    passed = va_sim >= gate_threshold
    curve, conf_threshold = [], None
    for t in np.round(np.arange(0.20, 0.96, 0.01), 2):
        acc_mask = passed & (conf >= t)
        cov = float(acc_mask.mean())
        sel_acc = float((pred[acc_mask] == labels[acc_mask]).mean()) if acc_mask.any() else float("nan")
        curve.append({"threshold": float(t), "coverage": cov, "selective_accuracy": sel_acc})
        if conf_threshold is None and acc_mask.sum() >= 20 and sel_acc >= target_precision:
            conf_threshold = float(t)
    if conf_threshold is None:
        conf_threshold = 0.90
    chosen = next(c for c in curve if c["threshold"] == conf_threshold)
    calib = {
        "confidence_threshold": conf_threshold,
        "target_selective_accuracy": target_precision,
        "val_coverage_at_threshold": chosen["coverage"],
        "val_selective_accuracy_at_threshold": chosen["selective_accuracy"],
        "val_accuracy_without_rejection": float((pred == labels).mean()),
        "domain_gate": {"method": "mean cosine similarity of ImageNet EfficientNet-B0 features to the "
                                  f"{knn_k} nearest training photographs",
                        "k": knn_k, "threshold": gate_threshold,
                        "val_percentile": gate_percentile,
                        "val_similarity_min_median": [float(va_sim.min()), float(np.median(va_sim))]},
        "selected_on": "validation partition only",
        "risk_coverage_curve": curve,
    }
    (MODELS / "calibration.json").write_text(json.dumps(calib, indent=2), encoding="utf-8")
    print(f"Calibration: confidence threshold {conf_threshold:.2f} (val coverage {chosen['coverage']:.2%}, "
          f"selective acc {chosen['selective_accuracy']:.2%}); gate threshold {gate_threshold:.3f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--freeze-epochs", type=int, default=2)
    ap.add_argument("--image-size", type=int, default=224)
    ap.add_argument("--calibrate-only", action="store_true")
    a = ap.parse_args()
    calibrate() if a.calibrate_only else train(a)
