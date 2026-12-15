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
- Taken by me with my phone ([phone model]) on [dates], in [places]. Originals are kept with EXIF metadata.
- **[N] photos**: [N1] with books + [N2] without books (to measure false boxes).
- Variation: library, home, café; daylight / lamp / dim light; near / far; books flat / standing / open / stacked / in hand / partly hidden.
- At most ~15 books per photo (no full shelves).
- No faces, names or personal data. Blurred if needed.
- Pushed to GitHub on [date], **before any training**. Never changed after.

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

### When to skip a book (no box)
- Less than **30%** of the book is visible.
- It is so small or blurry that you cannot recognise it as a book at 100% zoom.

### Empty photos (no target object)
- Photos with **no book anywhere**, including the background and the image edges.
- Places: corridors, canteen, empty desks, stairs.
- They have an empty label file. They test **false boxes**.

### Unclear cases
Decide using the rules above. If a rule does not cover the case:
choose, write the file name + decision + reason in `unclear_cases.md`,
and use the same decision for all similar cases.

### Examples
| Image | What is labeled | Why |
|---|---|---|
| `[examples/...]` | [ ] | [ ] |
| `[examples/...]` | [ ] | [ ] |
| `[examples/...]` | nothing | empty photo |

## How to reproduce
1. `notebooks/01_get_data.ipynb` — download and filter training/validation data (Colab, CPU).
2. `notebooks/02_train.ipynb` — [to be added]
3. `notebooks/03_evaluate.ipynb` — [to be added]
4. `python src/recompute_map.py` — [to be added]

## Results
[to be added after the final evaluation on the test set]

## AI use
[to be added]