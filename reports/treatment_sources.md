# Treatment & fertiliser guide - sources and verification

Data file: `data/treatment_recommendations.json`. Logic: `src/treatment.py`. Region: **Maharashtra**.

**Status: compiled from official sources, NOT yet reviewed by an agronomist / KVK scientist.**
This review should happen before the guide is used in the field.

## How entries were selected
1. **Chemical and biological products.** A product is included only when it has a CIB&RC label claim for the same crop and disease. Label claims come from *Major Uses of Pesticides*, as on 30.09.2026, published by the Govt. of India. The four lists used are:
   - fungicides
   - insecticides
   - bio-fungicides
   - bio-insecticides
2. **Verification.** Each row was extracted from the PDF tables and then checked against the raw text of the cited page. Rows whose product heading could not be confirmed were dropped. Diafenthiuron 50% WP on tomato was dropped for this reason.
3. **Doses.** Doses are copied from the label: formulation per hectare and spray water per hectare.
   - *Per litre* = label dose ÷ water volume.
   - *Per 15-litre pump* = per litre × 15.
   - Both are shown as approximate. `tests/test_treatment.py` checks the arithmetic.
4. **Close-crop claims.** Where only a closely related crop has a label claim, the UI states this explicitly:
   - chilli claims used for capsicum (same species, *Capsicum annuum*)
   - cucumber claims used for squash
5. **Excluded on purpose.** Streptomycin + tetracycline (streptocycline) is excluded. The Govt. of India issued a draft order prohibiting its agricultural use because of antimicrobial resistance. No final gazette notification was found, so its current legal status should be checked.
6. **Banned list.** The products used were checked against the CIB&RC list of banned and restricted pesticides (31.10.2026). That list restricts **mancozeb** on guava, jowar and tapioca only, none of which are our crops.

## Coverage
| Class | Chemical | Organic / biological | Fertiliser |
|---|---|---|---|
| Tomato early blight | Mancozeb 75% WG; Azoxystrobin 23% SC; Copper oxychloride 50% WP; Fluxapyroxad+Pyraclostrobin SC | *Bacillus subtilis* 1.5% LF; *Pseudomonas fluorescens* 1.75% WP (seed) | MPKV |
| Tomato Septoria leaf spot | Fluxapyroxad+Pyraclostrobin SC; Azoxystrobin+Boscalid WG | none registered | MPKV |
| Tomato late blight | Cymoxanil+Mancozeb WP; Mandipropamid 23.4% SC; Azoxystrobin 23% SC; Mancozeb 75% WP | none registered | MPKV |
| Tomato bacterial spot | Thiophanate-methyl+Kasugamycin SC | none registered | MPKV |
| Tomato mosaic virus | none (no cure for viruses) | none | MPKV |
| Tomato yellow leaf curl virus | Whitefly control: Imidacloprid 17.8% SL; Thiamethoxam 25% WG; Spiromesifen 22.9% SC | Azadirachtin 5%; *Verticillium lecanii* 1.5% LF; yellow sticky traps (MPKV) | MPKV |
| Tomato leaf mold | none (no label claim) | none registered | MPKV |
| Potato early blight | Mancozeb 75% WP; Copper oxychloride 50% WP; Chlorothalonil 75% WP | none registered | MPKV |
| Potato late blight | Metalaxyl-M+Mancozeb WP; Cymoxanil+Mancozeb WP; Mancozeb 75% WP | none registered | MPKV |
| Corn leaf blight | Mancozeb 75% WP; Pyraclostrobin 20% WG; Kresoxim-methyl 44.3% SC | none registered | MPKV (soil-test based) |
| Corn rust | Kresoxim-methyl 44.3% SC; Fluxapyroxad+Pyraclostrobin SC | none registered | MPKV (soil-test based) |
| Corn gray leaf spot | none (no label claim) | none registered | MPKV (soil-test based) |
| Bell pepper leaf spot | Copper oxychloride 50% WP; Kasugamycin 3% SL (chilli claims) | Cymbopogon extract EC (chilli claim) | not verified |
| Squash powdery mildew | Carbendazim 50% WP (cucurbits); Metrafenone SC (cucumber claim) | *Ampelomyces quisqualis* 2% WP (cucumber claim) | not verified |
| Grape black rot | none (not a reported disease in Maharashtra; no label claim) | none | NRC Grapes (test-based) |
| Apple scab / rust | not a Maharashtra crop | - | - |

## Fertiliser
Only Maharashtra recommendations that could be verified in the source text are given.

**Tomato** (MPKV Tomato Improvement Scheme):
- Semi-determinate hybrids: 20 t FYM + 300:150:150 kg N:P₂O₅:K₂O per hectare.
- Variety Dhanshree: 20 t FYM + 200:100:100 kg N:P₂O₅:K₂O per hectare.

**Potato** (MPKV): rabi potato on medium-deep black soils, 120:80:120 kg N:P₂O₅:K₂O per hectare.

**Maize** (MPKV): 10 t FYM + a soil-test-based dose, plus ZnSO₄ 25 kg/ha on zinc-deficient soils.

**Grape:** refer to NRC Grapes, Pune (petiole- and soil-test-based).

**No dose shown** for capsicum, squash, soybean or strawberry. The national and other-state sources found for these could not be verified (sites unreachable), so they were not used. For these crops the app tells users to follow their soil test and KVK advice.

## Sources
- CIB&RC fungicides MUP 30.09.2026 - https://ppqs.gov.in/sites/default/files/Fungicide%20MUP%20%20as%20on%2030.09.2026.pdf
- CIB&RC insecticides MUP 30.09.2026 - https://ppqs.gov.in/sites/default/files/MUP%20%28insecticide%29%20%2030.09.2026.pdf
- CIB&RC bio-fungicides MUP 30.09.2026 - https://ppqs.gov.in/sites/default/files/3.%20bio%20fungicides%20MUP%20as%20on%2030.09.2026.pdf
- CIB&RC bio-insecticides MUP 30.09.2026 - https://ppqs.gov.in/sites/default/files/MUP%20%28bio%20insecticide%29%2030.09.2026.pdf
- CIB&RC banned/restricted list 31.10.2026 - https://ppqs.gov.in/sites/default/files/list_of_pesticides_which_are_banned_refused_registration_and_restricted_in_use%20%2831.10.26%29.pdf
- MPKV Tomato Improvement Scheme - https://mpkv.ac.in/Uploads/Research/20260819_123737_3fbf99aa75c9858af9fe7ad9fbe7faaf.pdf
- MPKV vegetable recommendations - https://mpkv.ac.in/Uploads/Research/12.%20Vegetable_20200110053854.pdf
- MPKV maize recommendations - https://mpkv.ac.in/Uploads/Research/5.%20Maize_20200110053602.pdf
- ICAR-NRC Grapes, Pune - https://nrcgrapes.icar.gov.in/

## Updating
CIB&RC republishes these lists periodically. To update:
1. Download the new PDFs from https://ppqs.gov.in/divisions/cib-rc/major-uses-of-pesticides.
2. Re-check each row in `data/treatment_recommendations.json` against the cited page, and update the page numbers.
3. Run `python -m pytest tests`.
