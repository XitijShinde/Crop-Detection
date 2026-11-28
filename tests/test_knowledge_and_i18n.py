import json
import re

from conftest import MODELS, ROOT
from src.disease_information import LANGUAGES, get_disease_info, load_kb, load_translations


def model_classes():
    return [c["class_name"] for c in json.loads((MODELS / "class_names.json").read_text(encoding="utf-8"))]


def test_every_model_class_has_info_in_all_languages():
    for c in model_classes():
        for lang in LANGUAGES:
            info = get_disease_info(c, lang)
            assert info["available"], c
            assert info["crop"] and info["condition"] and info["description"]
            assert info["prevention"]
            if not info["healthy"]:
                for field in ("symptoms", "causes", "prevention", "management"):
                    assert len(info[field]) >= 2, (c, lang, field)


def test_language_lists_have_equal_length():
    for name, entry in load_kb()["classes"].items():
        for field in ("symptoms", "causes", "prevention", "management"):
            if field in entry:
                lens = {len(entry[field][lang]) for lang in LANGUAGES}
                assert len(lens) == 1, (name, field)


def test_missing_class_returns_safe_fallback():
    for lang in LANGUAGES:
        info = get_disease_info("Unknown crop disease that does not exist", lang)
        assert info["available"] is False
        assert "KVK" in info["message"]
        assert "symptoms" not in info and "management" not in info


def test_no_doses_or_concentrations_in_knowledge_base():
    text = (ROOT / "data" / "disease_information.json").read_text(encoding="utf-8").lower()
    for pattern in (r"\d\s*(ml|g|kg|l)\s*/\s*(l|ha|acre)", r"\d\s*ppm", r"\bdose of\b", r"\d+\s*%\s*(wp|ec|sc|wg)"):
        assert not re.search(pattern, text), pattern


def test_translation_files_have_identical_keys():
    keys = {lang: set(load_translations(lang)) for lang in LANGUAGES}
    assert keys["en"] == keys["hi"] == keys["mr"]
    for lang in LANGUAGES:
        assert all(str(v).strip() for v in load_translations(lang).values()), lang


def test_hindi_and_marathi_are_actually_translated():
    en, hi, mr = (load_translations(l) for l in LANGUAGES)
    for key in ("hero_title", "btn_analyze", "uncertain_message", "result_prevention"):
        assert hi[key] != en[key] and mr[key] != en[key] and hi[key] != mr[key]
        assert re.search("[ऀ-ॿ]", hi[key]) and re.search("[ऀ-ॿ]", mr[key])


def test_required_uncertain_message():
    assert load_translations("en")["uncertain_message"] == (
        "Unable to identify this image reliably. Please upload a clear photograph of a supported crop leaf.")


def test_all_template_and_js_keys_exist():
    en = load_translations("en")
    used = set()
    for f in list((ROOT / "templates").glob("*.html")):
        used |= set(re.findall(r'data-i18n="([a-z0-9_]+)"', f.read_text(encoding="utf-8")))
    js = (ROOT / "static" / "js" / "script.js").read_text(encoding="utf-8")
    used |= set(re.findall(r'"((?:err|result|uncertain|kb)_[a-z_]+)"', js))
    used |= {f"about_limit{i}" for i in range(1, 7)}
    used = {k for k in used if not k.endswith("_")}
    missing = sorted(k for k in used if k not in en)
    assert not missing, missing
    for reason in ("not_similar_to_supported_leaves", "low_confidence"):
        assert f"uncertain_reason_{reason}" in en
