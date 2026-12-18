# csci1409-book-detection

CSCI1409 Final Project (Option B): fine-tuned YOLO book detector tested on my own phone photos.

**Question:** does one change to the training setup — a larger input size (`imgsz` 640 → 960) — make a fine-tuned detector better at finding books on my own photos?

## Training & validation data
- Source: Open Images V7, class "Book" (boxes CC BY 4.0, images CC BY 2.0), downloaded with FiftyOne (`notebooks/01_get_data.ipynb`, seed 42).
- Removed images with group-of boxes (one box around many books) or depiction boxes (pictures of books), to match my labeling rules.
- **Train:** 1414 images, 3137 boxes.
- **Val:** 150 images, 744 boxes (official validation + official test splits + 13 random train images moved to val; no image is in both splits).
- Val has more and smaller boxes than train (5.0 vs 2.2 boxes per image; 37.2% vs 13.5% of boxes are smaller than 1% of the image).
- Known label noise in train: some books in stacks have no box (missing labels), some sheet music is labeled as Book, some books held by people have very small boxes.
- The dataset is not stored in this repository (too big). Run `notebooks/01_get_data.ipynb` to rebuild it.
- My own phone photos are used **only as the test set**.

## Test set collection
- Taken by me with my phone (iPhone 16 Pro Max) on 16–17 December 2026. Date and phone model are kept in the EXIF metadata (`data/test/photo_list.csv` lists each file's original name, date and phone).
- GPS location was removed for privacy (`src/prepare_photos.py`). Photos were resized to 1920 px on the long side so the repository can be pushed (`src/resize_test_images.py`); labels are normalized (0–1), so they did not change. Full-resolution originals are kept on my laptop.
- 125 photos taken; 26 removed before labeling (15 near-duplicates or too dark, 11 dense shelves) and 2 during labeling (test_064, test_125: stacks of thin spines that cannot be separated).
- **97 photos**: 82 with books + 15 without books (to measure false boxes); **383 boxes**, drawn by hand in makesense.ai.
- Variation: different rooms at home and bookshelves outside home; daylight / lamp / dim light; near / far; books flat / standing / open / stacked / in hand / partly hidden.
- At most ~15–20 books per photo; photos with dense rows or stacks of thin spines that cannot be separated were removed.
- No faces, names or personal data. Blurred if needed.
- Pushed to GitHub on 17 December 2026 (commit `255fc24`), **before any training**. Never changed after.

## Labeling rules — class `book` (id 0)

### What counts as a book
| Counts ✅ | Does not count ❌ |
|---|---|
| Hardcover and paperback books | Loose sheets of paper |
| Textbooks, dictionaries | Folders, binders, files |
| Notebooks / copybooks with a cover | Phones, tablets, e-readers |
| Open books | Pictures of books (posters, screens, covers printed on bags) |

Reason: a notebook and a book look the same to a camera, so I cannot reliably separate them in a photo.

### How to draw a box
1. **Tight box** around the *visible* part of the book only. Do not guess where hidden parts are.
2. **Open book** → one box around both pages and the cover.
3. **Book in a hand** → box the book only, not the hand. No faces in the photo.
4. **Stack of books** → one box per book, if its top and bottom edges are visible.
   If you cannot see where one book ends, box only the books you can separate,
   and write the file name in `unclear_cases.md`.
5. **Leaning book** → the smallest straight box that contains the whole visible book. Boxes of neighbouring books may overlap.
6. Thin copybooks (e.g. 12 pages) count as books if they have a cover; thickness does not matter.

### When to skip a book (no box)
- Less than **30%** of the book is visible.
- It is so small or blurry that you cannot recognise it as a book at 100% zoom.

### Empty photos (no target object)
- Photos with **no book anywhere**, including the background and the image edges.
- Examples: walls, windows, plants, a TV corner, a ceiling lamp, and look-alikes such as closed laptops and a folder.
- They have an empty label file. They test **false boxes**.

### Unclear cases
Decide using the rules above. If a rule does not cover the case:
choose, write the file name + decision + reason in `unclear_cases.md`,
and use the same decision for all similar cases.

### Examples
| Image | What is labeled | Why |
|---|---|---|
| `data/test/images/test_001.jpg` | 11 leaning books, overlapping straight boxes; white folder not boxed | leaning-book rule; folders are not books |
| `data/test/images/test_016.jpg` | 6 books of a diagonal stack | one box per book, all ends visible |
| `data/test/images/test_084.jpg` | nothing | empty photo with a look-alike (closed laptop) |

More decisions: `unclear_cases.md`.

## How to reproduce
Environment: Google Colab, Tesla T4, Python 3.13, ultralytics 8.4.244, torch 2.14.1 (`requirements.txt`).
1. `notebooks/01_get_data.ipynb` — download and filter training/validation data (CPU, seed 42).
2. `notebooks/02_train.ipynb` — 6 runs: `YOLO('yolo11n.pt').train(data=dataset.yaml, epochs=30, imgsz=640|960, batch=16, seed=0|1|2, deterministic=True)`. Log: `results/experiments.csv`, loss curves: `results/loss_curves.png`.
3. `notebooks/03_evaluate.ipynb` — threshold chosen on validation (best F1), test set evaluated once, predictions saved in `results/predictions/<run>/`.
4. Recompute any test number from the saved predictions, without running a model:
   ```
   python src/recompute_map.py --gt data/test/labels --pred results/predictions/img960_seed0 --conf 0.35
   ```
   (the exact command for each run is in `results/test_results.csv`).
5. `demo.ipynb` — one-cell inference on a new photo with `weights/best_960.pt` (or `weights/best_640.pt`).

## Results (test set = my 97 photos, mean ± std over seeds 0, 1, 2)
| Setup | Val mAP@0.5 | Test mAP@0.5 | Test precision | Test recall |
|---|---|---|---|---|
| Baseline, imgsz 640 | 0.164 ± 0.016 | 0.552 ± 0.011 | 0.72 ± 0.09 | 0.36 ± 0.07 |
| **Change, imgsz 960** | 0.151 ± 0.019 | **0.597 ± 0.010** | 0.75 ± 0.03 | 0.42 ± 0.03 |
| COCO YOLO11n, no fine-tuning | – | 0.607 | 0.46 | 0.68 |

- Input size 960 improves mAP@0.5 on my photos by +0.045, mostly through recall (medium boxes: recall 0.20 → 0.29). On validation it did not help.
- Negative result: the COCO model without fine-tuning is as good as the fine-tuned one; fine-tuning on Open Images (many unlabeled books) lowered recall.
- Errors: `results/errors_img640_seed2.csv` and `results/errors_img640_seed2/` (yellow = missed, red = false box, blue = correct, green = ground truth).
- Weights: `weights/best_640.pt`, `weights/best_960.pt` (chosen on validation).

## AI use
I used Claude (Anthropic), a chat assistant, to explain concepts, to draft the notebooks and helper scripts, to debug errors, and to help draft the report and slides. No coding agent edited this repository; I made every commit myself. I collected and labeled all test photos by hand, ran every notebook, and checked the code and every reported number.
