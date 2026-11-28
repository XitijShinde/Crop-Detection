"""
Kheti Check - Phase 1: dataset materialisation, audit and leakage-aware splitting.

The official PlantDoc repository cannot be checked out cleanly on Windows:
  * some filenames contain characters that are illegal on Windows (e.g. '?'),
  * some paths differ only by letter case (case-insensitive filesystem collision).

Instead of `git checkout`, every image blob is read straight from the cloned git
object store and written to a Windows-safe path inside dataset/PlantDoc-Dataset/.
The original repository path of every file is preserved in dataset/manifest.csv,
and the git object store itself is never modified (the original data is preserved).

Outputs
  dataset/manifest.csv            one row per image, with audit + partition info
  reports/dataset_audit.md        full audit report
  reports/class_distribution.csv  per-class counts
  reports/dataset_issues.md       corrupted files, duplicates, leakage, exclusions

Usage:  python training/prepare_dataset.py
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
import subprocess
import sys
import threading
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "dataset" / "PlantDoc-Dataset"
MANIFEST = ROOT / "dataset" / "manifest.csv"
REPORTS = ROOT / "reports"
REPO_URL = "https://github.com/pratikkayal/PlantDoc-Dataset.git"

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tif", ".tiff", ".jfif"}
# Hamming distance (out of 64 bits) on a DCT perceptual hash at or below which two
# images are treated as near-duplicates. 6/64 is conservative: it catches re-encodes,
# resizes and small crops/watermarks while rarely matching genuinely different photos.
NEAR_DUP_THRESHOLD = 6
# A class must have at least this many usable training images AND at least one
# official test image to be included in the model (otherwise it cannot be evaluated).
MIN_TRAIN_IMAGES = 20
VAL_FRACTION_FOLDS = 6  # 1 of 6 folds (~17%) of the training data -> validation
SEED = 42


# --------------------------------------------------------------------------- git
def ensure_clone() -> None:
    if (REPO / ".git").exists():
        return
    REPO.parent.mkdir(parents=True, exist_ok=True)
    print("Cloning official PlantDoc repository (no checkout)...")
    subprocess.run(["git", "clone", "--no-checkout", "--quiet", REPO_URL, str(REPO)], check=True)


def list_blobs() -> list[tuple[str, str]]:
    out = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "-z", "HEAD"],
                         check=True, capture_output=True).stdout.decode("utf-8")
    blobs = []
    for entry in filter(None, out.split("\0")):
        meta, path = entry.split("\t", 1)
        _mode, kind, sha = meta.split()
        if kind == "blob":
            blobs.append((sha, path))
    return blobs


def read_blobs(shas: list[str]) -> dict[str, bytes]:
    """Stream blob contents using one `git cat-file --batch` process."""
    proc = subprocess.Popen(["git", "-C", str(REPO), "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def feed():  # write from a thread so a full stdout pipe cannot deadlock us
        proc.stdin.write(("\n".join(shas) + "\n").encode())
        proc.stdin.close()

    threading.Thread(target=feed, daemon=True).start()
    data = {}
    for _ in shas:
        header = proc.stdout.readline().decode().split()
        sha, size = header[0], int(header[2])
        data[sha] = proc.stdout.read(size)
        proc.stdout.read(1)  # trailing newline
    proc.wait()
    return data


_ILLEGAL = re.compile(r'[<>:"|?*\x00-\x1f]')


def safe_local_path(repo_path: str, sha: str, used: set[str]) -> str:
    parts = repo_path.split("/")
    name = parts[-1]
    stem, ext = (name.rsplit(".", 1) + [""])[:2] if "." in name else (name, "")
    ext = ("." + ext) if ext else ""
    stem = _ILLEGAL.sub("_", stem).rstrip(" .")
    ext = _ILLEGAL.sub("_", ext)
    if len(stem) > 100:  # keep total path under Windows MAX_PATH
        stem = stem[:90] + "_" + sha[:8]
    candidate = "/".join(parts[:-1] + [stem + ext])
    n = 1
    while candidate.lower() in used:  # case-insensitive collision
        candidate = "/".join(parts[:-1] + [f"{stem}__case{n}{ext}"])
        n += 1
    used.add(candidate.lower())
    return candidate


# ---------------------------------------------------------------------- hashing
def phash(gray: np.ndarray) -> int:
    small = cv2.resize(gray, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
    dct = cv2.dct(small)[:8, :8]
    bits = (dct > np.median(dct.ravel()[1:])).ravel()  # median excludes the DC term
    return int("".join("1" if b else "0" for b in bits), 2)


def inspect_image(raw: bytes) -> dict:
    info = {"readable": False, "format": "", "width": 0, "height": 0, "mode": "",
            "blank": False, "phash": "", "error": ""}
    try:
        with Image.open(io.BytesIO(raw)) as im:
            im.verify()
        with Image.open(io.BytesIO(raw)) as im:
            info["format"] = im.format or ""
            info["mode"] = im.mode
            im = ImageOps.exif_transpose(im).convert("RGB")
            arr = np.asarray(im)
        info["width"], info["height"] = arr.shape[1], arr.shape[0]
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        info["blank"] = bool(gray.std() < 3.0)
        info["phash"] = f"{phash(gray):016x}"
        info["readable"] = True
    except Exception as exc:  # corrupted / unsupported
        info["error"] = f"{type(exc).__name__}: {exc}"[:200]
    return info


def hamming_matrix(hashes: np.ndarray) -> np.ndarray:
    x = hashes[:, None] ^ hashes[None, :]
    # popcount for uint64
    x = x - ((x >> np.uint64(1)) & np.uint64(0x5555555555555555))
    x = (x & np.uint64(0x3333333333333333)) + ((x >> np.uint64(2)) & np.uint64(0x3333333333333333))
    x = (x + (x >> np.uint64(4))) & np.uint64(0x0F0F0F0F0F0F0F0F)
    return ((x * np.uint64(0x0101010101010101)) >> np.uint64(56)).astype(np.uint8)


class UnionFind:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


# ------------------------------------------------------------------------- main
def main() -> None:
    ensure_clone()
    REPORTS.mkdir(exist_ok=True)
    blobs = list_blobs()
    non_images = [p for _, p in blobs if not (p.startswith(("train/", "test/")) and p.count("/") == 2)]
    image_blobs = [(s, p) for s, p in blobs if p.startswith(("train/", "test/")) and p.count("/") == 2]
    print(f"{len(blobs)} files in repo, {len(image_blobs)} under train/ and test/")

    # Materialise top-level metadata files (README, LICENSE) as-is.
    meta = read_blobs([s for s, p in blobs if p in non_images])
    for s, p in blobs:
        if p in non_images and "/" not in p:
            (REPO / p).write_bytes(meta[s])

    contents = read_blobs([s for s, _ in image_blobs])
    used: set[str] = set()
    rows = []
    for sha, path in image_blobs:
        split, cls, fname = path.split("/")
        raw = contents[sha]
        local = safe_local_path(path, sha, used)
        dest = REPO / local
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.stat().st_size != len(raw):
            dest.write_bytes(raw)
        ext = Path(fname).suffix.lower()
        row = {"repo_path": path, "local_path": local, "split": split, "class_name": cls,
               "git_sha": sha, "md5": hashlib.md5(raw).hexdigest(), "bytes": len(raw),
               "extension": ext, "renamed": local != path}
        row.update(inspect_image(raw))
        rows.append(row)
    print(f"Materialised {len(rows)} files")

    # ------------------------------------------------ duplicates / near-duplicates
    ok = [i for i, r in enumerate(rows) if r["readable"]]
    uf = UnionFind(len(rows))
    by_md5 = defaultdict(list)
    for i in ok:
        by_md5[rows[i]["md5"]].append(i)
    exact_pairs = []
    for idx in by_md5.values():
        for j in idx[1:]:
            uf.union(idx[0], j)
            exact_pairs.append((idx[0], j))
    hashes = np.array([int(rows[i]["phash"], 16) for i in ok], dtype=np.uint64)
    dist = hamming_matrix(hashes)
    ii, jj = np.where(np.triu(dist <= NEAR_DUP_THRESHOLD, k=1))
    near_pairs = []
    for a, b in zip(ii, jj):
        ia, ib = ok[a], ok[b]
        if rows[ia]["md5"] == rows[ib]["md5"]:
            continue
        near_pairs.append((ia, ib, int(dist[a, b])))
        uf.union(ia, ib)
    for i, r in enumerate(rows):
        r["group_id"] = uf.find(i)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r["group_id"]].append(i)

    # ----------------------------------------------------------- leakage + labels
    for i, r in enumerate(rows):
        members = groups[r["group_id"]]
        r["dup_group_size"] = len(members)
        r["dup_in_test"] = any(rows[m]["split"] == "test" for m in members if m != i)
        r["dup_in_train"] = any(rows[m]["split"] == "train" for m in members if m != i)
        r["label_conflict"] = len({rows[m]["class_name"] for m in members}) > 1

    train_counts = Counter(r["class_name"] for r in rows if r["split"] == "train")
    test_counts = Counter(r["class_name"] for r in rows if r["split"] == "test")
    all_classes = sorted(set(train_counts) | set(test_counts), key=str.lower)

    # ------------------------------------------------------- partition assignment
    for r in rows:
        r["partition"], r["exclusion_reason"] = "", ""
        if not r["readable"]:
            r["partition"], r["exclusion_reason"] = "excluded", "unreadable/corrupted"
        elif r["blank"]:
            r["partition"], r["exclusion_reason"] = "excluded", "blank image"
        elif r["split"] == "test":
            r["partition"] = "test"  # official test set is never modified
        elif r["dup_in_test"]:
            r["partition"], r["exclusion_reason"] = "excluded", "duplicate/near-duplicate of an official test image"
        elif r["label_conflict"]:
            r["partition"], r["exclusion_reason"] = "excluded", "same photo appears under different class labels"

    # De-duplicate within train: keep one representative per duplicate group.
    seen_groups = set()
    for r in rows:
        if r["split"] == "train" and r["partition"] == "":
            if r["group_id"] in seen_groups:
                r["partition"], r["exclusion_reason"] = "excluded", "duplicate within training set (one copy kept)"
            seen_groups.add(r["group_id"])

    usable_train = Counter(r["class_name"] for r in rows if r["split"] == "train" and r["partition"] == "")
    supported = [c for c in all_classes if usable_train[c] >= MIN_TRAIN_IMAGES and test_counts[c] > 0]
    unsupported = [c for c in all_classes if c not in supported]
    for r in rows:
        if r["class_name"] in unsupported and r["partition"] in ("", "test"):
            r["partition"], r["exclusion_reason"] = "excluded", "class not supported (too few images / no test images)"

    # Group-aware stratified train/validation split (near-duplicates stay together).
    cand = [i for i, r in enumerate(rows) if r["partition"] == ""]
    y = [rows[i]["class_name"] for i in cand]
    g = [rows[i]["group_id"] for i in cand]
    sgkf = StratifiedGroupKFold(n_splits=VAL_FRACTION_FOLDS, shuffle=True, random_state=SEED)
    _, val_idx = next(sgkf.split(np.zeros(len(cand)), y, g))
    val_set = {cand[k] for k in val_idx}
    for i in cand:
        rows[i]["partition"] = "val" if i in val_set else "train"

    # Strict leakage-aware test subset: official test images with no duplicate in the
    # original training folder at all.
    for r in rows:
        r["clean_test"] = r["partition"] == "test" and not r["dup_in_train"]

    # -------------------------------------------------------------- write outputs
    fields = ["repo_path", "local_path", "split", "class_name", "partition", "exclusion_reason",
              "clean_test", "readable", "blank", "format", "extension", "mode", "width", "height",
              "bytes", "md5", "phash", "git_sha", "group_id", "dup_group_size", "dup_in_train",
              "dup_in_test", "label_conflict", "renamed", "error"]
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})

    part_counts = defaultdict(Counter)
    for r in rows:
        part_counts[r["class_name"]][r["partition"]] += 1
        if r["clean_test"]:
            part_counts[r["class_name"]]["clean_test"] += 1
    with (REPORTS / "class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class_name", "official_train", "official_test", "total", "used_train",
                    "used_val", "used_test", "clean_test", "excluded", "supported"])
        for c in all_classes:
            pc = part_counts[c]
            w.writerow([c, train_counts[c], test_counts[c], train_counts[c] + test_counts[c],
                        pc["train"], pc["val"], pc["test"], pc["clean_test"], pc["excluded"],
                        "yes" if c in supported else "no"])

    write_reports(rows, all_classes, supported, unsupported, train_counts, test_counts,
                  part_counts, exact_pairs, near_pairs, non_images)
    print(f"Supported classes: {len(supported)}; unsupported: {unsupported}")
    print("Partitions:", dict(Counter(r["partition"] for r in rows)),
          "clean_test:", sum(r["clean_test"] for r in rows))


def write_reports(rows, all_classes, supported, unsupported, train_counts, test_counts,
                  part_counts, exact_pairs, near_pairs, non_images):
    n = len(rows)
    unreadable = [r for r in rows if not r["readable"]]
    blank = [r for r in rows if r["blank"]]
    renamed = [r for r in rows if r["renamed"]]
    cross_exact = [(a, b) for a, b in exact_pairs if rows[a]["split"] != rows[b]["split"]]
    cross_near = [(a, b, d) for a, b, d in near_pairs if rows[a]["split"] != rows[b]["split"]]
    leaked_test = [r for r in rows if r["split"] == "test" and r["dup_in_train"]]
    conflicts = {r["group_id"] for r in rows if r["label_conflict"]}
    fmt = Counter(r["format"] or "UNREADABLE" for r in rows)
    ext = Counter(r["extension"] or "(none)" for r in rows)
    ws = np.array([r["width"] for r in rows if r["readable"]])
    hs = np.array([r["height"] for r in rows if r["readable"]])
    crops = Counter()
    for c in all_classes:
        crops[crop_of(c)] += train_counts[c] + test_counts[c]

    L = ["# PlantDoc Dataset Audit", "",
         f"Source: official repository {REPO_URL} (HEAD of default branch, cloned with git).", "",
         "## Summary", "",
         f"- Image files under `train/` and `test/`: **{n}**",
         f"  - official train: **{sum(train_counts.values())}**, official test: **{sum(test_counts.values())}**",
         f"- Other repository files: {', '.join(non_images)}",
         f"- Disease/health classes: **{len(all_classes)}** (train folders: {len(train_counts)}, test folders: {len(test_counts)})",
         f"- Crops: **{len(crops)}** ({', '.join(sorted(crops))})",
         f"- Unreadable/corrupted images: **{len(unreadable)}**",
         f"- Blank (near-uniform) images: **{len(blank)}**",
         f"- Exact duplicate pairs (identical bytes): **{len(exact_pairs)}** (of which across train/test: {len(cross_exact)})",
         f"- Near-duplicate pairs (pHash Hamming <= {NEAR_DUP_THRESHOLD}/64, not byte-identical): **{len(near_pairs)}** (across train/test: {len(cross_near)})",
         f"- Official test images that also appear (exactly or nearly) in official train: **{len(leaked_test)}** of {sum(test_counts.values())}",
         f"- Duplicate groups whose copies carry *different* class labels: **{len(conflicts)}**",
         f"- Files that needed a Windows-safe local name: **{len(renamed)}** (original names kept in `dataset/manifest.csv`)",
         "",
         "## Windows extraction handling", "",
         "A normal `git checkout` fails on Windows because some filenames contain `?` (illegal on Windows) and "
         "some paths differ only in letter case. `training/prepare_dataset.py` therefore reads every blob "
         "directly from the git object store and writes it to a Windows-safe path. No image is lost; the "
         "original repository path, git blob SHA and MD5 of every file are recorded in `dataset/manifest.csv`. "
         "The git history (original data) is untouched.", "",
         "## Image properties", "",
         f"- Formats (as decoded): {dict(fmt)}",
         f"- File extensions: {dict(ext)}",
         f"- Width  min/median/max: {ws.min()}/{int(np.median(ws))}/{ws.max()} px",
         f"- Height min/median/max: {hs.min()}/{int(np.median(hs))}/{hs.max()} px", "",
         "## Images per crop", "", "| Crop | Images |", "|---|---|"]
    L += [f"| {c} | {k} |" for c, k in sorted(crops.items())]
    L += ["", "## Images per class", "",
          "| Class | Crop | Official train | Official test | Used train | Used val | Used test | Clean test | Excluded | Supported |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c in all_classes:
        pc = part_counts[c]
        L.append(f"| {c} | {crop_of(c)} | {train_counts[c]} | {test_counts[c]} | {pc['train']} | {pc['val']} | "
                 f"{pc['test']} | {pc['clean_test']} | {pc['excluded']} | {'yes' if c in supported else '**no**'} |")
    tot = Counter(r["partition"] for r in rows)
    L += ["", "## Partitions used for modelling", "",
          f"- train: {tot['train']}, validation: {tot['val']}, official test: {tot['test']}, excluded: {tot['excluded']}",
          f"- leakage-aware ('clean') test subset: {sum(r['clean_test'] for r in rows)} images", "",
          "Partition rules (in order):",
          "1. Unreadable or blank images are excluded.",
          "2. The official test folder is kept exactly as published (never used for training, tuning or threshold selection).",
          "3. Training images that are exact or near duplicates of any official test image are excluded from training/validation, so the model never sees a test photograph.",
          "4. Training duplicate groups whose copies carry different labels are excluded (ambiguous ground truth).",
          "5. Within the training folder only one copy of each duplicate group is kept.",
          f"6. Classes with fewer than {MIN_TRAIN_IMAGES} usable training images or with no official test images are not supported by the model.",
          f"7. The remaining training images are split into train/validation with a group-aware stratified split (StratifiedGroupKFold, 1 of {VAL_FRACTION_FOLDS} folds, seed {SEED}); near-duplicates always stay in the same partition.",
          "8. 'Clean test' = official test images that have no exact/near duplicate anywhere in the original train folder. Metrics are reported on both the full official test set and this subset.",
          ""]
    if unsupported:
        L += ["## Classes not supported by the model", ""]
        L += [f"- **{c}**: {train_counts[c]} train / {test_counts[c]} test images - too few images to train or evaluate reliably." for c in unsupported]
        L.append("")
    L += ["## Licence and attribution", "",
          "PlantDoc is published under CC BY 4.0 (see `dataset/PlantDoc-Dataset/LICENSE.txt`). The images were "
          "collected from internet sources; the licence of the dataset compilation does not necessarily resolve "
          "the copyright of every underlying photograph. **Review before any commercial distribution.**", "",
          "Citation: Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020). "
          "PlantDoc: A Dataset for Visual Plant Disease Detection. In Proceedings of the 7th ACM IKDD CoDS "
          "and 25th COMAD (pp. 249-253)."]
    (REPORTS / "dataset_audit.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # --------------------------------------------------------------- issues file
    I = ["# PlantDoc Dataset Issues", "",
         "All issues below were found automatically by `training/prepare_dataset.py`. No source file was "
         "deleted or renamed in the repository; exclusions only affect which files are used for modelling.", ""]
    I += ["## 1. Unreadable / corrupted images", ""]
    I += [f"- `{r['repo_path']}` - {r['error']}" for r in unreadable] or ["- None found."]
    I += ["", "## 2. Blank images", ""]
    I += [f"- `{r['repo_path']}`" for r in blank] or ["- None found."]
    I += ["", "## 3. Windows filename problems", "",
          f"{len(renamed)} files were written with a Windows-safe local name:", ""]
    I += [f"- `{r['repo_path']}` -> `{r['local_path']}`" for r in renamed]
    I += ["", "## 4. Train/test leakage (official split)", "",
          f"{len(leaked_test)} of {sum(test_counts.values())} official test images "
          f"({100 * len(leaked_test) / max(1, sum(test_counts.values())):.1f}%) have an exact or near-duplicate in the official "
          "training folder. The official test set is therefore not fully independent. Mitigation: the duplicate "
          "training copies are removed from training, and metrics are also reported on the 'clean test' subset.", "",
          "| Test image | Duplicate in train | Hamming |", "|---|---|---|"]
    for a, b in cross_exact:
        t, tr = (a, b) if rows[a]["split"] == "test" else (b, a)
        I.append(f"| `{rows[t]['repo_path']}` | `{rows[tr]['repo_path']}` | 0 (identical) |")
    for a, b, d in cross_near:
        t, tr = (a, b) if rows[a]["split"] == "test" else (b, a)
        I.append(f"| `{rows[t]['repo_path']}` | `{rows[tr]['repo_path']}` | {d} |")
    I += ["", "## 5. Duplicates with conflicting labels", ""]
    groups = defaultdict(list)
    for r in rows:
        if r["label_conflict"]:
            groups[r["group_id"]].append(r)
    if not groups:
        I.append("- None found.")
    for gid, members in groups.items():
        I.append("- " + "; ".join(f"`{m['repo_path']}`" for m in members))
    I += ["", "## 6. Duplicates within the same split", ""]
    within = [(a, b, 0) for a, b in exact_pairs if rows[a]["split"] == rows[b]["split"]] + \
             [(a, b, d) for a, b, d in near_pairs if rows[a]["split"] == rows[b]["split"]]
    I.append(f"{len(within)} pairs. Only one copy of each group is used for training.")
    I += [""] + [f"- `{rows[a]['repo_path']}` ~ `{rows[b]['repo_path']}` (Hamming {d})" for a, b, d in within]
    I += ["", "## 7. Class imbalance and tiny classes", "",
          f"Largest class: {max(train_counts.values())} training images; smallest: {min(train_counts.values())}. "
          "Class-weighted loss is used during training. Classes with very small test sets (fewer than 10 "
          "images) produce unstable per-class metrics; see the evaluation report."]
    if unsupported:
        I += ["", "Unsupported classes (excluded from the model):"] + [f"- {c}" for c in unsupported]
    I += ["", "## 8. Other known PlantDoc characteristics", "",
          "- Images were scraped from the internet: varying resolution, watermarks, collages, text overlays and "
          "illustrations are present.",
          "- Several 'healthy' classes (e.g. Apple leaf, Tomato leaf) are named only by crop; they mean *healthy leaf*.",
          "- Near-duplicate detection uses a 64-bit DCT perceptual hash; heavily cropped or mirrored copies of the "
          "same photo may not be detected."]
    (REPORTS / "dataset_issues.md").write_text("\n".join(I) + "\n", encoding="utf-8")


CROPS = ["Apple", "Bell_pepper", "Blueberry", "Cherry", "Corn", "Peach", "Potato", "Raspberry",
         "Soyabean", "Squash", "Strawberry", "Tomato", "grape"]


def crop_of(cls: str) -> str:
    for c in CROPS:
        if cls.lower().startswith(c.lower()):
            return {"Bell_pepper": "Bell pepper", "grape": "Grape", "Soyabean": "Soybean"}.get(c, c)
    return cls.split()[0]


if __name__ == "__main__":
    sys.exit(main())
