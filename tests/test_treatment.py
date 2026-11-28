"""Maharashtra treatment and fertiliser guide."""
import io
import json
import re

from conftest import MODELS, NEGATIVES, ROOT
from src.disease_information import LANGUAGES, load_kb, load_translations
from src.treatment import get_treatment, load_treatments

DATA = load_treatments()


def model_classes():
    return [c for c in json.loads((MODELS / "class_names.json").read_text(encoding="utf-8"))]


def all_items():
    for name, entry in DATA["classes"].items():
        for kind in ("chemical", "organic"):
            for item in entry.get(kind, []):
                yield name, kind, item


def test_every_disease_class_has_options_or_a_reason():
    for c in model_classes():
        for lang in LANGUAGES:
            t = get_treatment(c["class_name"], lang)
            if c["healthy"]:
                assert not t["chemical"] and not t["organic"]
                continue
            assert t["chemical"] or t["chemical_reason"], c
            assert t["organic"] or t["organic_reason"], c


def test_all_entries_are_model_classes():
    names = {c["class_name"] for c in model_classes()}
    assert set(DATA["classes"]) <= names


def test_every_product_is_sourced_and_complete():
    for name, kind, item in all_items():
        assert item["source"] in DATA["sources"], (name, item)
        if item.get("practice"):
            assert all(item["text"][lang] for lang in LANGUAGES)
            continue
        assert item["product"] and item["label"] and isinstance(item["page"], int), (name, item)
        assert item["dose_ha"] or item.get("note"), (name, item)
        if item.get("note"):
            assert all(item["note"][lang] for lang in LANGUAGES)


def test_per_litre_matches_label_dose_and_water():
    """Per-litre values must be the arithmetic conversion of dose / water."""
    for name, kind, item in all_items():
        if not item.get("per_l") or "per litre" in item["dose_ha"] or "%" in item["dose_ha"]:
            continue
        dose = [float(x) for x in re.findall(r"[\d.]+", item["dose_ha"].split("(")[0])]
        water = [float(x) for x in re.findall(r"[\d.]+", item["water_l_ha"])]
        factor = 1000 if re.search(r"\b(kg|L)\b", item["dose_ha"]) else 1
        lo_expected = min(dose) * factor / max(water)
        hi_expected = max(dose) * factor / min(water)
        lo, hi = item["per_l"]
        assert abs(lo - lo_expected) <= 0.06 * lo_expected + 0.01, (name, item["product"], lo, lo_expected)
        assert abs(hi - hi_expected) <= 0.06 * hi_expected + 0.01, (name, item["product"], hi, hi_expected)


def test_no_antibiotic_streptocycline():
    text = json.dumps([i for _, _, i in all_items()]).lower()
    assert "streptomycin" not in text and "streptocycline" not in text and "tetracycline" not in text


def test_label_crop_matches_or_is_explained():
    """A product registered for a different crop must carry an explanatory note."""
    kb = load_kb()["classes"]
    aliases = {"Corn (maize)": ("maize", "corn"), "Bell pepper": ("capsicum",), "Squash": ("squash", "cucurbit")}
    for name, kind, item in all_items():
        if item.get("practice"):
            continue
        crop = kb[name]["crop"]["en"]
        words = aliases.get(crop, (crop.lower(),))
        label = item["label"].lower()
        if not any(w in label for w in words):
            entry = DATA["classes"][name]
            assert item.get("note") or entry.get("chemical_note"), (name, item["product"])


def test_fertilizer_and_reason_keys_translated():
    keys = set(load_translations("en"))
    for c in model_classes():
        t = get_treatment(c["class_name"])
        for r in (t["chemical_reason"], t["organic_reason"]):
            if r:
                assert f"reason_{r}" in keys
        f = t["fertilizer"]
        if not f["available"] and f.get("reason"):
            assert f["reason"] in keys
    for _, _, item in all_items():
        if not item.get("practice"):
            assert f"type_{item['type']}" in keys


def test_tomato_fertilizer_is_mpkv():
    f = get_treatment("Tomato Early blight leaf")["fertilizer"]
    assert f["available"] and "300 kg N" in f["items"][0]["text"]
    assert "mpkv.ac.in" in f["items"][0]["source"]["url"]


def test_api_returns_treatment_only_for_confident_results(client, manifest):
    import csv
    with (ROOT / "reports" / "test_predictions.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["policy_status"] == "ok" and r["correct"] == "True"]
    local = {m["repo_path"]: m["local_path"] for m in manifest}
    raw = (ROOT / "dataset" / "PlantDoc-Dataset" / local[rows[0]["repo_path"]]).read_bytes()
    body = client.post("/predict", data={"image": (io.BytesIO(raw), "a.jpg")}, content_type="multipart/form-data").get_json()
    assert body["status"] == "ok"
    assert set(body["treatment"]) == set(LANGUAGES)
    with (NEGATIVES / "sources.csv").open(encoding="utf-8") as f:
        lake = next(r for r in csv.DictReader(f) if r["label"] == "lake")
    body = client.post("/predict", data={"image": (io.BytesIO((NEGATIVES / lake["file"]).read_bytes()), "l.jpg")},
                       content_type="multipart/form-data").get_json()
    assert body["status"] == "uncertain" and "treatment" not in body
