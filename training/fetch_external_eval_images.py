"""
Download a small set of EVALUATION-ONLY images from Wikimedia Commons:
  * negatives  - unrelated scenes (lake, road, building, animals, people, ...) that a
                 crop-disease model must NOT diagnose;
  * external   - crop leaf photos that are not part of PlantDoc, used as a sanity
                 check of behaviour on new images.
These images are never used for training, validation or threshold selection.
Sources and licences are recorded in tests/data/<set>/sources.csv.

Usage: python training/fetch_external_eval_images.py
"""
from __future__ import annotations

import csv
import io
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tests" / "data"
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "KhetiCheckEvaluation/1.0 (educational research script)"}

NEGATIVE_QUERIES = {
    "lake": "lake landscape", "river": "river landscape", "road": "highway road", "street": "city street",
    "building": "building facade", "house": "house exterior", "dog": "dog portrait", "cat": "domestic cat",
    "cow": "cow pasture", "bird": "bird perched", "person": "portrait photograph man", "car": "car parked",
    "food": "plate of food", "sky": "clouds sky", "beach": "sandy beach", "mountain": "mountain peak",
    "lawn": "grass lawn", "forest": "forest trees", "flower": "rose flower", "computer": "laptop computer",
}
EXTERNAL_QUERIES = {
    "Tomato leaf late blight": "Phytophthora infestans tomato leaf",
    "Potato leaf late blight": "Phytophthora infestans potato leaf",
    "Apple Scab Leaf": "Venturia inaequalis apple leaf",
    "Corn rust leaf": "Puccinia sorghi",
    "Squash Powdery mildew leaf": "powdery mildew squash leaf",
    "grape leaf black rot": "Guignardia bidwellii",
    "Tomato Septoria leaf spot": "Septoria lycopersici",
    "Apple rust leaf": "Gymnosporangium juniperi-virginianae apple leaf",
}


def search(query: str, n: int) -> list[dict]:
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
              "gsrnamespace": 6, "gsrlimit": n * 3, "prop": "imageinfo", "iiprop": "url|extmetadata|mime",
              "iiurlwidth": 640}
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        pages = json.load(r).get("query", {}).get("pages", {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") in ("image/jpeg", "image/png") and ii.get("thumburl"):
            meta = ii.get("extmetadata", {})
            out.append({"title": p["title"], "url": ii["thumburl"], "page": ii.get("descriptionurl", ""),
                        "licence": meta.get("LicenseShortName", {}).get("value", "")})
    return out[:n]


def fetch(sets: dict, folder: str, per_query: int) -> None:
    dest = OUT / folder
    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    if (dest / "sources.csv").exists():  # resume: keep what was already downloaded
        with (dest / "sources.csv").open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if (dest / r["file"]).exists()]
    done = {r["label"] for r in rows}
    for label, query in sets.items():
        if label in done:
            continue
        hits = None
        for attempt in range(4):
            try:
                hits = search(query, per_query)
                break
            except Exception as exc:
                print(f"search failed for {query} ({exc}); retrying")
                time.sleep(10 * (attempt + 1))
        if hits is None:
            continue
        time.sleep(2)
        for k, h in enumerate(hits):
            name = re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_") + f"_{k + 1}.jpg"
            try:
                req = urllib.request.Request(h["url"], headers=UA)
                with urllib.request.urlopen(req, timeout=30) as r:
                    img = Image.open(io.BytesIO(r.read())).convert("RGB")
                img.save(dest / name, quality=92)
                rows.append({"file": name, "label": label, "query": query, **h})
            except Exception as exc:
                print(f"download failed {h['url']}: {exc}")
            time.sleep(1.0)
    with (dest / "sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "label", "query", "title", "url", "page", "licence"])
        w.writeheader()
        w.writerows(rows)
    print(f"{folder}: {len(rows)} images")


if __name__ == "__main__":
    fetch(NEGATIVE_QUERIES, "negatives", 3)
    fetch(EXTERNAL_QUERIES, "external_leaves", 3)
