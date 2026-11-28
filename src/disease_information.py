"""Lookup of verified disease information for a model class, with a safe fallback."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB_PATH = ROOT / "data" / "disease_information.json"
TRANSLATIONS = ROOT / "data" / "translations"
LANGUAGES = ("en", "hi", "mr")
FIELDS = ("description", "symptoms", "causes", "prevention", "management")


@lru_cache(maxsize=1)
def load_kb(path: str = str(KB_PATH)) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def load_translations(lang: str) -> dict:
    lang = lang if lang in LANGUAGES else "en"
    return json.loads((TRANSLATIONS / f"{lang}.json").read_text(encoding="utf-8"))


def _pick(value, lang):
    if isinstance(value, dict):
        return value.get(lang) or value.get("en")
    return value


def get_disease_info(class_name: str, lang: str = "en", kb: dict | None = None) -> dict:
    """Return display-ready information for *class_name* in *lang*.

    If the class is missing from the knowledge base, a fallback is returned with
    ``available = False`` and no disease-specific advice (nothing is invented)."""
    kb = kb or load_kb()
    lang = lang if lang in LANGUAGES else "en"
    entry = kb["classes"].get(class_name)
    if entry is None:
        return {"available": False, "class_name": class_name,
                "message": load_translations(lang)["kb_missing"]}
    info = {"available": True, "class_name": class_name, "healthy": bool(entry.get("healthy")),
            "crop": _pick(entry["crop"], lang), "condition": _pick(entry["condition"], lang),
            "pathogen": entry.get("pathogen", ""), "references": entry.get("references", [])}
    if info["healthy"]:
        tpl = kb["healthy_template"]
        info.update(description=_pick(tpl["description"], lang), symptoms=[], causes=[],
                    prevention=_pick(tpl["prevention"], lang), management=[])
    else:
        for f in FIELDS:
            info[f] = _pick(entry.get(f, [] if f != "description" else ""), lang)
    return info


def all_languages(class_name: str) -> dict:
    return {lang: get_disease_info(class_name, lang) for lang in LANGUAGES}
