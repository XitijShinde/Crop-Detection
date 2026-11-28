# PlantDoc Dataset Audit

Source: official repository https://github.com/pratikkayal/PlantDoc-Dataset.git (HEAD of default branch, cloned with git).

## Summary

- Image files under `train/` and `test/`: **2578**
  - official train: **2342**, official test: **236**
- Other repository files: LICENSE.txt, PlantDoc_Examples.png, README.md
- Disease/health classes: **28** (train folders: 28, test folders: 27)
- Crops: **13** (Apple, Bell pepper, Blueberry, Cherry, Corn, Grape, Peach, Potato, Raspberry, Soybean, Squash, Strawberry, Tomato)
- Unreadable/corrupted images: **0**
- Blank (near-uniform) images: **0**
- Exact duplicate pairs (identical bytes): **12** (of which across train/test: 11)
- Near-duplicate pairs (pHash Hamming <= 6/64, not byte-identical): **60** (across train/test: 5)
- Official test images that also appear (exactly or nearly) in official train: **15** of 236
- Duplicate groups whose copies carry *different* class labels: **31**
- Files that needed a Windows-safe local name: **128** (original names kept in `dataset/manifest.csv`)

## Windows extraction handling

A normal `git checkout` fails on Windows because some filenames contain `?` (illegal on Windows) and some paths differ only in letter case. `training/prepare_dataset.py` therefore reads every blob directly from the git object store and writes it to a Windows-safe path. No image is lost; the original repository path, git blob SHA and MD5 of every file are recorded in `dataset/manifest.csv`. The git history (original data) is untouched.

## Image properties

- Formats (as decoded): {'JPEG': 2571, 'PNG': 5, 'MPO': 2}
- File extensions: {'.jpg': 2576, '.jpeg': 1, '.png': 1}
- Width  min/median/max: 115/800/6000 px
- Height min/median/max: 69/667/6000 px

## Images per crop

| Crop | Images |
|---|---|
| Apple | 273 |
| Bell pepper | 132 |
| Blueberry | 117 |
| Cherry | 57 |
| Corn | 376 |
| Grape | 133 |
| Peach | 112 |
| Potato | 222 |
| Raspberry | 119 |
| Soybean | 65 |
| Squash | 130 |
| Strawberry | 96 |
| Tomato | 746 |

## Images per class

| Class | Crop | Official train | Official test | Used train | Used val | Used test | Clean test | Excluded | Supported |
|---|---|---|---|---|---|---|---|---|---|
| Apple leaf | Apple | 82 | 9 | 68 | 13 | 9 | 9 | 1 | yes |
| Apple rust leaf | Apple | 79 | 10 | 65 | 13 | 10 | 10 | 1 | yes |
| Apple Scab Leaf | Apple | 83 | 10 | 68 | 14 | 10 | 10 | 1 | yes |
| Bell_pepper leaf | Bell pepper | 53 | 8 | 44 | 9 | 8 | 8 | 0 | yes |
| Bell_pepper leaf spot | Bell pepper | 62 | 9 | 48 | 10 | 9 | 9 | 4 | yes |
| Blueberry leaf | Blueberry | 106 | 11 | 87 | 18 | 11 | 10 | 1 | yes |
| Cherry leaf | Cherry | 47 | 10 | 40 | 7 | 10 | 10 | 0 | yes |
| Corn Gray leaf spot | Corn | 64 | 4 | 51 | 10 | 4 | 3 | 3 | yes |
| Corn leaf blight | Corn | 180 | 12 | 144 | 29 | 12 | 10 | 7 | yes |
| Corn rust leaf | Corn | 106 | 10 | 88 | 17 | 10 | 10 | 1 | yes |
| grape leaf | Grape | 57 | 12 | 47 | 9 | 12 | 11 | 1 | yes |
| grape leaf black rot | Grape | 56 | 8 | 46 | 9 | 8 | 8 | 1 | yes |
| Peach leaf | Peach | 103 | 9 | 83 | 18 | 9 | 9 | 2 | yes |
| Potato leaf early blight | Potato | 109 | 8 | 81 | 15 | 8 | 6 | 13 | yes |
| Potato leaf late blight | Potato | 97 | 8 | 74 | 15 | 8 | 5 | 8 | yes |
| Raspberry leaf | Raspberry | 112 | 7 | 92 | 19 | 7 | 7 | 1 | yes |
| Soyabean leaf | Soybean | 57 | 8 | 46 | 10 | 8 | 8 | 1 | yes |
| Squash Powdery mildew leaf | Squash | 124 | 6 | 102 | 20 | 6 | 6 | 2 | yes |
| Strawberry leaf | Strawberry | 88 | 8 | 73 | 15 | 8 | 8 | 0 | yes |
| Tomato Early blight leaf | Tomato | 79 | 9 | 57 | 10 | 9 | 9 | 12 | yes |
| Tomato leaf | Tomato | 55 | 8 | 47 | 8 | 8 | 8 | 0 | yes |
| Tomato leaf bacterial spot | Tomato | 101 | 9 | 80 | 17 | 9 | 7 | 4 | yes |
| Tomato leaf late blight | Tomato | 101 | 10 | 76 | 14 | 10 | 9 | 11 | yes |
| Tomato leaf mosaic virus | Tomato | 44 | 10 | 36 | 7 | 10 | 10 | 1 | yes |
| Tomato leaf yellow virus | Tomato | 70 | 6 | 54 | 12 | 6 | 5 | 4 | yes |
| Tomato mold leaf | Tomato | 85 | 6 | 69 | 15 | 6 | 6 | 1 | yes |
| Tomato Septoria leaf spot | Tomato | 140 | 11 | 107 | 22 | 11 | 10 | 11 | yes |
| Tomato two spotted spider mites leaf | Tomato | 2 | 0 | 0 | 0 | 0 | 0 | 2 | **no** |

## Partitions used for modelling

- train: 1873, validation: 375, official test: 236, excluded: 94
- leakage-aware ('clean') test subset: 221 images

Partition rules (in order):
1. Unreadable or blank images are excluded.
2. The official test folder is kept exactly as published (never used for training, tuning or threshold selection).
3. Training images that are exact or near duplicates of any official test image are excluded from training/validation, so the model never sees a test photograph.
4. Training duplicate groups whose copies carry different labels are excluded (ambiguous ground truth).
5. Within the training folder only one copy of each duplicate group is kept.
6. Classes with fewer than 20 usable training images or with no official test images are not supported by the model.
7. The remaining training images are split into train/validation with a group-aware stratified split (StratifiedGroupKFold, 1 of 6 folds, seed 42); near-duplicates always stay in the same partition.
8. 'Clean test' = official test images that have no exact/near duplicate anywhere in the original train folder. Metrics are reported on both the full official test set and this subset.

## Classes not supported by the model

- **Tomato two spotted spider mites leaf**: 2 train / 0 test images - too few images to train or evaluate reliably.

## Licence and attribution

PlantDoc is published under CC BY 4.0 (see `dataset/PlantDoc-Dataset/LICENSE.txt`). The images were collected from internet sources; the licence of the dataset compilation does not necessarily resolve the copyright of every underlying photograph. **Review before any commercial distribution.**

Citation: Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020). PlantDoc: A Dataset for Visual Plant Disease Detection. In Proceedings of the 7th ACM IKDD CoDS and 25th COMAD (pp. 249-253).
