# Kheti Check

Kheti Check is a local web application that screens crop leaf photographs for diseases. You upload one photo of a leaf. The app checks the image, runs a trained deep-learning model and shows the crop, the condition (a disease or a healthy leaf) and the model's confidence. It also shows symptoms, prevention and management guidance in **English, Hindi or Marathi**. When the model is not sure, it says so and gives no diagnosis.

> Kheti Check is a screening aid, not a laboratory diagnosis. The Maharashtra treatment guide (pesticide doses from official CIB&RC label claims, MPKV fertiliser doses) has **not yet been reviewed by an agronomist**. Users must follow the product label and confirm with their local Krishi Vigyan Kendra (KVK).

---

## 1. Quick start (Windows)

1. Install **Python 3.9–3.12** from <https://www.python.org/downloads/>. During setup, tick **"Add python.exe to PATH"**.
2. Double-click **`START.bat`**.
   - The first run creates a virtual environment (`.venv`) and installs the dependencies (about 1 GB download, several minutes).
   - Later runs start in a few seconds.
   - The website opens automatically at **<http://127.0.0.1:5000>**.
3. Keep the black window open while you use the site.
4. To stop the app, close that window, press `Ctrl+C` in it, or double-click **`STOP.bat`**.

An internet connection is needed only for the first-time installation and for the web fonts. The model runs fully offline on the CPU, and no GPU is needed.

### Troubleshooting

| Problem | Fix |
|---|---|
| "Python 3.9 or newer was not found" | Install Python and tick "Add python.exe to PATH", or reinstall it with that option. Close and reopen the window afterwards. |
| Dependency installation fails | Check your internet connection and run `START.bat` again. Behind a proxy, set `HTTPS_PROXY` first. To start from scratch, delete the `.venv` folder. |
| "Trained model file ... is missing" | The `models/` folder must contain `best_model.pth`, `class_names.json`, `calibration.json`, `domain_gate.pth` and `domain_bank.pt`. Copy it from the delivered package or retrain (section 6). |
| Port 5000 is already in use | Run `STOP.bat`, or set another port: `set KHETI_PORT=5050` and then run `START.bat`. |
| The browser did not open | Open <http://127.0.0.1:5000> yourself. |
| Status check | Open <http://127.0.0.1:5000/health>. It should show `"model_loaded": true`. |

---

### Using it from phones or deploying it
To use the app from phones on the same Wi-Fi, or to put it on a public server with HTTPS, see **`deploy/DEPLOYMENT.md`**. Ready-made server config files are in `deploy/`. To host it free on Render, follow **`deploy/RENDER_FREE.md`**.

---

## 2. What the app does

| Route | Purpose |
|---|---|
| `GET /` | Home page: hero, how it works, upload and diagnosis, supported crops, benefits |
| `GET /about` | What the app does, the dataset, the model, measured performance, limitations and citation |
| `POST /predict` | Multipart field `image`. Validates the image and runs the model. Returns JSON: `status` is `ok`, `uncertain` or `error`, plus disease information in all 3 languages |
| `GET /health` | Shows whether the backend and the model are loaded |

**Prediction pipeline:** upload → validation → model → decision policy → knowledge base → result.

1. **Upload validation** (`src/image_validation.py`):
   - Accepts JPG, PNG, WEBP and BMP only, up to 10 MB, and at least 64×64 pixels.
   - Rejects corrupted or truncated files, decompression bombs, blank images, images that are too dark or too bright, and extremely blurred images.
   - Uploads are processed in memory and never written to disk.
2. **Model** (`src/predictor.py`): EfficientNet-B0 classifier, using the top-3 probabilities.
3. **Conservative decision policy.** Both checks must pass, otherwise the app shows *"Unable to identify this image reliably. Please upload a clear photograph of a supported crop leaf."*
   - **Domain gate:** the photo is compared with the training photographs using features from a frozen ImageNet EfficientNet-B0. If the mean cosine similarity to its 3 nearest training photos is below the threshold, the photo is rejected. This catches lakes, roads, buildings, animals and other unrelated scenes.
   - **Confidence threshold:** the top softmax probability must reach the threshold.
   - Both thresholds were selected on **validation data only**.
4. **Knowledge base** (`data/disease_information.json`): verified, non-chemical guidance in 3 languages. If a class has no entry, the app shows a safe fallback that tells the user to consult a KVK. Uncertain results never show disease-specific advice.
5. **Maharashtra treatment and fertiliser guide** (`data/treatment_recommendations.json`, `src/treatment.py`). Shown only for confident results.
   - **Chemical control:** products with a Government of India CIB&RC label claim for that crop and disease. Each shows the label dose per hectare, the spray water, approximate amounts per litre and per 15-litre pump, the pre-harvest waiting period, and the source PDF with page number.
   - **Organic / biological control:** registered biological products and MPKV practices, such as yellow sticky traps for whitefly.
   - **General fertiliser guide:** MPKV Rahuri doses for tomato and potato, and the soil-test-based maize recommendation. Other crops show "follow your soil test / KVK".
   - **Safe-use rules for pesticides.**
   - **Where nothing applies** (virus diseases, no label claim, crops not grown in Maharashtra), the app explains why instead of suggesting a product.
   - **Excluded on purpose:** streptocycline (an antibiotic) is never suggested.
   - See `reports/treatment_sources.md` for sources and verification.

The ML model is the only authority for the crop and disease prediction. No chatbot or LLM is involved.

---

## 3. Dataset: PlantDoc

The model uses only the official repository, <https://github.com/pratikkayal/PlantDoc-Dataset>, cloned into `dataset/PlantDoc-Dataset/`.

**Windows extraction issue.** A normal `git checkout` fails on Windows for two reasons:

- 128 filenames contain characters that Windows does not allow, such as `?`.
- 6 paths differ only in letter case.

`training/prepare_dataset.py` therefore reads every image directly from the git object store and writes it to a Windows-safe path. No image is lost. `dataset/manifest.csv` records each file's original repository path, git SHA, MD5, audit results and partition.

| Audit result | Value |
|---|---|
| Images (official train / test) | 2,578 (2,342 / 236) |
| Class folders / crops | 28 / 13 |
| Corrupted or blank images | 0 / 0 |
| Exact duplicate pairs (across train/test) | 12 (11) |
| Near-duplicate pairs, pHash Hamming ≤ 6 (across train/test) | 60 (5) |
| Official test images that also appear in train | **15 of 236** (leakage) |
| Duplicate groups filed under *different* labels | 31 (label noise) |

**How leakage was handled:**

- The official test set is kept unchanged.
- Training copies of test photos, conflicting-label duplicates and within-train duplicates are excluded from training.
- Train and validation are split with a group-aware stratified split, so near-duplicates always stay together.
- Metrics are reported on the full official test set and on a **leakage-clean subset** of 221 images.
- The class *Tomato two spotted spider mites leaf* has only 2 images and no test images. It is **not supported**.

Final partitions: 1,873 train, 375 validation, 236 test, 94 excluded.

Full details are in `reports/dataset_audit.md`, `reports/dataset_issues.md` and `reports/class_distribution.csv`.

### Supported classes (27)

| Crop | Conditions |
|---|---|
| Apple | Healthy, Scab, Rust |
| Bell pepper | Healthy, Leaf spot |
| Blueberry | Healthy |
| Cherry | Healthy |
| Corn (maize) | Gray leaf spot, Leaf blight, Rust |
| Grape | Healthy, Black rot |
| Peach | Healthy |
| Potato | Early blight, Late blight |
| Raspberry | Healthy |
| Soybean | Healthy |
| Squash | Powdery mildew |
| Strawberry | Healthy |
| Tomato | Healthy, Early blight, Septoria leaf spot, Bacterial spot, Late blight, Mosaic virus, Yellow leaf curl virus, Leaf mold |

---

## 4. Model and training

- **Architecture:** EfficientNet-B0, pretrained on ImageNet (torchvision), with a new dropout and linear head. Transfer learning; nothing was trained from scratch. EfficientNet-B0 is accurate for its small size (~16 MB) and fast on a CPU.
- **Input:** 288×288 pixels with ImageNet normalisation. A 224-pixel run was also trained; the 288-pixel model was kept because it scored higher on *validation* macro-F1 (0.699 vs 0.693).
- **Augmentation:** random resized crop, horizontal and vertical flips, rotation, colour jitter, blur and random erasing.
- **Imbalance:** inverse-frequency class-weighted cross-entropy with label smoothing 0.1.
- **Optimisation:**
  - AdamW with a one-cycle learning-rate schedule.
  - The backbone is frozen for the first 2 epochs.
  - Mixed precision on CUDA, with automatic CPU fallback.
  - Early stopping (patience 8) on validation macro-F1.
  - Best epoch: 12 of 20.
- **Training hardware:** NVIDIA RTX 5060 Laptop GPU, about 20 s per epoch.
- **Saved files:** `models/best_model.pth`, `models/class_names.json`, `models/calibration.json`, `models/domain_gate.pth` and `models/domain_bank.pt`.

## 5. Measured performance

Measured on the **official PlantDoc test set**, which was never used for training, tuning or threshold selection.

| Metric | Official test (236) | Leakage-clean test (221) |
|---|---|---|
| Top-1 accuracy | **67.4%** | 69.2% |
| Top-3 accuracy | 90.7% | 90.5% |
| Macro F1 | **0.669** | 0.683 |
| Weighted F1 | 0.673 | 0.692 |
| Answered by the app (not "uncertain") | 79.2% | 78.7% |
| Accuracy on answered images | 73.3% | 75.9% |

Validation results: 73.6% accuracy and 0.699 macro-F1. The thresholds were set to reach about 80% accuracy on answered *validation* photos; on the test set this came out at 73–76%.

**Unrelated images:** 60 evaluation-only Wikimedia Commons photos were tested (lakes, rivers, roads, streets, buildings, houses, dogs, cats, cows, birds, people, cars, food, sky, beaches, mountains, lawns, forests, flowers, laptops). **All 60 were rejected.**

**New leaf photos from outside PlantDoc:** 20 Commons photos were tested. 12 were answered, and 9 of those were correct. This is a small qualitative check.

**Weak classes** (test F1 below 0.5):

- Corn gray leaf spot
- Tomato bacterial spot
- Cherry (healthy)
- Potato late blight
- Bell pepper leaf spot

Every test class has only 4–12 images, so per-class numbers are unstable.

Full results are in `reports/evaluation_report.md`, `confusion_matrix.png`, `classification_report.txt`, `per_class_metrics.csv`, `accuracy_curve.png` and `loss_curve.png`.

### Known limitations

- Only the 27 classes above are supported. Any other crop or disease returns "unable to identify", or in the worst case a wrong supported class.
- PlantDoc is small and noisy: 31 duplicate photos are filed under conflicting labels. Similar diseases, such as early vs. late blight or gray leaf spot vs. leaf blight, are confused most often.
- PlantDoc has no negative examples. The domain gate rejected every unrelated test photo, but it cannot be guaranteed for every non-leaf image. Plant-like scenes are the most likely to slip through.
- The app sees only one leaf photo. It cannot assess the field, roots, weather or crop history.
- **Treatment guide:** the guide covers Maharashtra only, its doses are copied from CIB&RC label claims as of 30.09.2026, and it has not yet been reviewed by an agronomist. Capsicum and squash use label claims for chilli and cucumber, which the app says explicitly. Fertiliser doses for capsicum, squash, soybean and strawberry are not yet included because no verified Maharashtra source was found.
- **Licence caveat:** PlantDoc is CC BY 4.0, but its images were collected from the internet. The dataset licence may not settle the copyright of every image. **Review this before any commercial distribution.** The evaluation-only Commons images in `tests/data/` have their own licences, recorded in `sources.csv`.

---

## 6. Retraining the model

Use a GPU if you have one. For CUDA, install a CUDA build of PyTorch from <https://pytorch.org/get-started/locally/>.

```bat
.venv\Scripts\activate
python training\prepare_dataset.py     :: clone/materialise PlantDoc, audit, leakage-aware splits
python training\train.py --image-size 288    :: train + calibrate thresholds on validation data
python training\fetch_external_eval_images.py   :: (optional) evaluation-only negatives / new leaves
python training\evaluate.py            :: test-set metrics and reports
python -m pytest tests                 :: automated tests
```

Useful `train.py` options are `--epochs`, `--batch-size`, `--lr`, `--patience`, `--image-size` and `--calibrate-only`. `START.bat` never retrains.

## 7. Tests

`python -m pytest tests` runs 49 tests, covering:

- model loading and class-name mapping
- valid, invalid and corrupted uploads
- the prediction API
- confidence and domain rejection
- the missing-knowledge fallback
- translation completeness and language switching data
- startup without a model
- the full upload → result flow, for both a real leaf and a lake photo
- treatment-guide sourcing, the per-litre arithmetic, the antibiotic exclusion, and that uncertain results never receive treatment

## 8. Project structure

```
app.py                 Flask app (routes, error handling)
START.bat / STOP.bat   Windows start / stop
src/                   model.py, predictor.py, image_validation.py, disease_information.py, treatment.py
training/              prepare_dataset.py, train.py, evaluate.py, fetch_external_eval_images.py
data/                  disease_information.json, treatment_recommendations.json, translations/{en,hi,mr}.json
templates/             base.html, index.html, result.html, about.html
static/                css/style.css, js/script.js, images/
models/                trained model and calibration
reports/               dataset audit, training curves, evaluation reports
dataset/               PlantDoc-Dataset (git clone) + manifest.csv
tests/                 pytest suite and evaluation-only images
```

## 9. Dataset citation

> Davinder Singh, Naman Jain, Pranjali Jain, Pratik Kayal, Sudhakar Kumawat, and Nipun Batra. 2020. *PlantDoc: A Dataset for Visual Plant Disease Detection.* In Proceedings of the 7th ACM IKDD CoDS and 25th COMAD (CoDS COMAD 2020), 249–253. https://doi.org/10.1145/3371158.3371196

The PlantDoc licence (CC BY 4.0) is preserved in `dataset/PlantDoc-Dataset/LICENSE.txt`.
