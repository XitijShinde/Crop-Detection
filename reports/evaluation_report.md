# Kheti Check - Model Evaluation Report

Model: EfficientNet-B0 (ImageNet pretrained, fine-tuned on PlantDoc). Best epoch 12 of 20 (early stopping on validation macro-F1).

All numbers below were measured on data that was never used for training, augmentation, hyper-parameter tuning or threshold selection.

## Headline results

| Metric | Official test set | Leakage-clean test subset |
|---|---|---|
| Images | 236 | 221 |
| Top-1 accuracy | 67.4% | 69.2% |
| Top-3 accuracy | 90.7% | 90.5% |
| Macro F1 | 0.669 | 0.683 |
| Weighted F1 | 0.673 | 0.692 |
| Macro precision / recall | 0.708 / 0.677 | 0.724 / 0.696 |
| Answered by the app (not 'uncertain') | 79.2% | 78.7% |
| Accuracy on answered images | 73.3% | 75.9% |

Validation (used for model selection): accuracy 73.6%, macro F1 0.699.

**Leakage note.** 15 official test images have an exact or near duplicate in the official training folder. Those training copies were removed before training, so the model never saw them; the 'clean' subset additionally drops those 15 test images. See `dataset_issues.md`.

## Prediction policy (uncertainty handling)

- Confidence threshold: **0.39** (smallest threshold whose accepted validation predictions reached 80.0% accuracy; validation coverage 83.2%).
- Domain gate threshold: **0.478** mean cosine similarity of ImageNet EfficientNet-B0 features to the 3 nearest training photographs (2.5th percentile of validation photos, i.e. ~97.5% of genuine leaf photos pass).
- Upload validation rejected 0 official test images.
- If either check fails the app shows: *"Unable to identify this image reliably. Please upload a clear photograph of a supported crop leaf."* and gives no disease advice.

## Unrelated (non-leaf) images

60 evaluation-only photos from Wikimedia Commons (lakes, rivers, roads, streets, buildings, houses, dogs, cats, cows, birds, people, cars, food, sky, beach, mountains, lawns, forests, flowers, laptops).

- Rejected (not diagnosed): **100.0%** (domain gate 60, low confidence 0, upload validation 0)

**Limitation:** PlantDoc contains no negative examples, so this rejection cannot be guaranteed. Plant-like scenes (lawns, forests, flowers, foliage of unsupported crops) are the most likely to slip through.

## New leaf photos from outside PlantDoc

20 Wikimedia Commons images retrieved by disease name (some are close-ups, microscope images or whole plants rather than single leaves). Answered: 12, of which correct: 9. Details: `external_leaf_results.csv`. This is a small qualitative check, not a benchmark.

## Per-class results (official test set)

| Class | Train imgs | Test imgs | Precision | Recall | F1 | Answered | Reliability |
|---|---|---|---|---|---|---|---|
| Corn Gray leaf spot | 51 | 4 | 0.12 | 0.25 | 0.17 | 100.0% | very small test set - metric unstable; poor test performance |
| Tomato leaf bacterial spot | 80 | 9 | 0.18 | 0.22 | 0.20 | 66.7% | very small test set - metric unstable; poor test performance |
| Cherry leaf | 40 | 10 | 1.00 | 0.20 | 0.33 | 80.0% | few training images; poor test performance |
| Potato leaf late blight | 74 | 8 | 0.36 | 0.50 | 0.42 | 87.5% | very small test set - metric unstable; poor test performance |
| Bell_pepper leaf spot | 48 | 9 | 0.60 | 0.33 | 0.43 | 88.9% | few training images; very small test set - metric unstable; poor test performance |
| Potato leaf early blight | 81 | 8 | 0.57 | 0.50 | 0.53 | 100.0% | very small test set - metric unstable |
| Tomato mold leaf | 69 | 6 | 0.44 | 0.67 | 0.53 | 50.0% | very small test set - metric unstable |
| Tomato leaf late blight | 76 | 10 | 0.62 | 0.50 | 0.56 | 70.0% | ok |
| Apple Scab Leaf | 68 | 10 | 0.71 | 0.50 | 0.59 | 60.0% | ok |
| Tomato leaf mosaic virus | 36 | 10 | 0.71 | 0.50 | 0.59 | 60.0% | few training images |
| Apple leaf | 68 | 9 | 0.44 | 0.89 | 0.59 | 77.8% | very small test set - metric unstable |
| Corn leaf blight | 144 | 12 | 0.64 | 0.58 | 0.61 | 100.0% | ok |
| Blueberry leaf | 87 | 11 | 0.70 | 0.64 | 0.67 | 54.5% | ok |
| Tomato Septoria leaf spot | 107 | 11 | 0.60 | 0.82 | 0.69 | 81.8% | ok |
| Apple rust leaf | 65 | 10 | 0.86 | 0.60 | 0.71 | 60.0% | ok |
| Tomato leaf | 47 | 8 | 0.83 | 0.62 | 0.71 | 62.5% | few training images; very small test set - metric unstable |
| Soyabean leaf | 46 | 8 | 1.00 | 0.62 | 0.77 | 75.0% | few training images; very small test set - metric unstable |
| Bell_pepper leaf | 44 | 8 | 0.70 | 0.88 | 0.78 | 62.5% | few training images; very small test set - metric unstable |
| Tomato Early blight leaf | 57 | 9 | 0.73 | 0.89 | 0.80 | 88.9% | very small test set - metric unstable |
| Corn rust leaf | 88 | 10 | 1.00 | 0.80 | 0.89 | 80.0% | ok |
| Peach leaf | 83 | 9 | 0.89 | 0.89 | 0.89 | 88.9% | very small test set - metric unstable |
| Squash Powdery mildew leaf | 102 | 6 | 0.86 | 1.00 | 0.92 | 100.0% | very small test set - metric unstable |
| Tomato leaf yellow virus | 54 | 6 | 0.86 | 1.00 | 0.92 | 83.3% | very small test set - metric unstable |
| grape leaf black rot | 46 | 8 | 1.00 | 0.88 | 0.93 | 75.0% | few training images; very small test set - metric unstable |
| Raspberry leaf | 92 | 7 | 0.88 | 1.00 | 0.93 | 100.0% | very small test set - metric unstable |
| Strawberry leaf | 73 | 8 | 0.89 | 1.00 | 0.94 | 100.0% | very small test set - metric unstable |
| grape leaf | 47 | 12 | 0.92 | 1.00 | 0.96 | 100.0% | few training images |

Rows are sorted from worst to best F1. Every PlantDoc test class has at most 12 images, so a single image changes per-class recall by 8-25 percentage points - treat per-class numbers as indicative only.

## Most frequent confusions

| True | Predicted as | Count |
|---|---|---|
| Corn leaf blight | Corn Gray leaf spot | 5 |
| Cherry leaf | Apple leaf | 5 |
| Tomato leaf bacterial spot | Tomato Septoria leaf spot | 4 |
| Potato leaf early blight | Potato leaf late blight | 4 |
| Bell_pepper leaf spot | Tomato leaf bacterial spot | 4 |
| Tomato leaf late blight | Potato leaf late blight | 3 |
| Corn Gray leaf spot | Corn leaf blight | 3 |
| Tomato leaf mosaic virus | Tomato mold leaf | 2 |
| Potato leaf late blight | Tomato leaf late blight | 2 |
| Potato leaf late blight | Potato leaf early blight | 2 |

## Files

- `accuracy_curve.png`, `loss_curve.png`, `training_history.csv` - training curves
- `confusion_matrix.png`, `confusion_matrix.csv`
- `classification_report.txt`, `classification_report.csv`, `per_class_metrics.csv`
- `test_predictions.csv` - every official test image with prediction and policy decision
- `negative_image_results.csv`, `external_leaf_results.csv`
- `metrics.json` - machine-readable summary
