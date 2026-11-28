"""Maharashtra treatment options (chemical, organic/biological) and general fertiliser guide.

All products and doses come from data/treatment_recommendations.json, which is compiled
from official CIB&RC label claims and MPKV (Rahuri) recommendations. Nothing is generated:
if a class has no verified entry, a safe "consult KVK" reason is returned instead.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from src.disease_information import LANGUAGES, load_kb

ROOT = Path(__file__).resolve().parents[1]
TREATMENT_PATH = ROOT / "data" / "treatment_recommendations.json"
PUMP_LITRES = 15  # common knapsack sprayer size


@lru_cache(maxsize=1)
def load_treatments(path: str = str(TREATMENT_PATH)) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _pick(value, lang):
    if isinstance(value, dict) and ("en" in value or lang in value):
        return value.get(lang) or value.get("en")
    return value


def _fmt(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def _product(item: dict, lang: str, sources: dict) -> dict:
    out = {k: item.get(k, "") for k in ("product", "type", "label", "dose_ha", "water_l_ha", "unit", "phi_days", "page")}
    out["practice"] = bool(item.get("practice"))
    out["text"] = _pick(item.get("text"), lang) if item.get("text") else ""
    out["note"] = _pick(item.get("note"), lang) if item.get("note") else ""
    per_l = item.get("per_l")
    if per_l:
        lo, hi = per_l
        out["per_litre"] = _fmt(lo) if lo == hi else f"{_fmt(lo)}-{_fmt(hi)}"
        out["per_pump"] = _fmt(lo * PUMP_LITRES) if lo == hi else f"{_fmt(lo * PUMP_LITRES)}-{_fmt(hi * PUMP_LITRES)}"
    else:
        out["per_litre"] = out["per_pump"] = ""
    src = sources.get(item.get("source", ""), {})
    out["source"] = {"id": item.get("source", ""), "title": src.get("title", ""), "url": src.get("url", "")}
    return out


def _fertilizer(crop_en: str, data: dict, lang: str) -> dict:
    sources = data["sources"]
    if crop_en in data.get("not_maharashtra_crops", []):
        return {"available": False, "reason": "fert_not_maharashtra", "items": []}
    entry = data["fertilizer"].get(crop_en)
    if not entry:
        return {"available": False, "reason": "fert_unavailable_generic", "items": []}
    if not entry.get("available"):
        src = sources.get(entry.get("source", ""), {})
        return {"available": False, "reason": "", "note": _pick(entry.get("note"), lang), "items": [],
                "source": {"title": src.get("title", ""), "url": src.get("url", "")}}
    items = []
    for it in entry["items"]:
        src = sources.get(it["source"], {})
        items.append({"text": _pick(it["text"], lang), "source": {"title": src.get("title", ""), "url": src.get("url", "")}})
    return {"available": True, "items": items}


def get_treatment(class_name: str, lang: str = "en", data: dict | None = None) -> dict:
    data = data or load_treatments()
    lang = lang if lang in LANGUAGES else "en"
    sources = data["sources"]
    kb_entry = load_kb()["classes"].get(class_name, {})
    entry = data["classes"].get(class_name)
    crop_en = (entry or {}).get("fertilizer_crop") or (kb_entry.get("crop", {}) or {}).get("en", "")
    result = {
        "region": "Maharashtra",
        "healthy": bool(kb_entry.get("healthy")),
        "fertilizer": _fertilizer(crop_en, data, lang),
        "chemical": [], "organic": [],
        "chemical_reason": "", "organic_reason": "", "chemical_note": "",
        "review_status": data["_meta"]["review_status"],
    }
    if result["healthy"]:
        return result
    if entry is None:
        result["chemical_reason"] = result["organic_reason"] = "no_label_claim"
        return result
    if entry.get("not_maharashtra"):
        result["chemical_reason"] = result["organic_reason"] = "not_maharashtra"
        return result
    result["chemical"] = [_product(i, lang, sources) for i in entry.get("chemical", [])]
    result["organic"] = [_product(i, lang, sources) for i in entry.get("organic", [])]
    result["chemical_reason"] = "" if result["chemical"] else entry.get("chemical_reason", "no_label_claim")
    result["organic_reason"] = "" if result["organic"] else entry.get("organic_reason", "no_biological")
    result["chemical_note"] = _pick(entry.get("chemical_note"), lang) if entry.get("chemical_note") else ""
    return result


def treatment_all_languages(class_name: str) -> dict:
    return {lang: get_treatment(class_name, lang) for lang in LANGUAGES}
