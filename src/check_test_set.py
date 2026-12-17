"""
Check my hand-labeled test set before it is pushed (and frozen).

- every image has a label file (creates an EMPTY one for photos with no books);
- no label file without an image;
- every line is "0 x_center y_center width height", all numbers between 0 and 1;
- keeps data/test/photo_list.csv in sync with the images that are left;
- prints statistics for the README and the report.

Usage (from the repo folder):
    python src/check_test_set.py
"""
import csv
from pathlib import Path

ROOT = Path("data/test")
IMG_DIR, LBL_DIR = ROOT / "images", ROOT / "labels"

images = {p.stem: p for p in IMG_DIR.glob("*.jpg")}
labels = {p.stem: p for p in LBL_DIR.glob("*.txt")}

problems = []

# 1. label files without an image (e.g. a photo I removed)
for stem in sorted(set(labels) - set(images)):
    problems.append(f"label without image: {labels[stem].name} (delete it)")

# 2. images without a label file -> photo with no books -> empty file
created = []
for stem in sorted(set(images) - set(labels)):
    (LBL_DIR / f"{stem}.txt").write_text("")
    created.append(stem)

# 3. check every label line
n_boxes, empty, areas, per_image = 0, [], [], {}
for stem in sorted(images):
    lines = [l for l in (LBL_DIR / f"{stem}.txt").read_text().splitlines() if l.strip()]
    per_image[stem] = len(lines)
    if not lines:
        empty.append(stem)
    for i, line in enumerate(lines, 1):
        parts = line.split()
        if len(parts) != 5:
            problems.append(f"{stem}.txt line {i}: expected 5 numbers, got '{line}'")
            continue
        cls, *xywh = parts
        if cls != "0":
            problems.append(f"{stem}.txt line {i}: class is {cls}, expected 0 (book)")
        vals = [float(v) for v in xywh]
        if not all(0 <= v <= 1 for v in vals) or vals[2] == 0 or vals[3] == 0:
            problems.append(f"{stem}.txt line {i}: numbers outside 0..1 or zero size: {line}")
        areas.append(vals[2] * vals[3])
        n_boxes += 1

# 4. keep photo_list.csv in sync
csv_path = ROOT / "photo_list.csv"
if csv_path.exists():
    rows = list(csv.reader(open(csv_path, encoding="utf-8")))
    kept = [rows[0]] + [r for r in rows[1:] if Path(r[0]).stem in images]
    csv.writer(open(csv_path, "w", newline="", encoding="utf-8")).writerows(kept)

# 5. report
print(f"images:                 {len(images)}")
print(f"  with books:           {len(images) - len(empty)}")
print(f"  without books:        {len(empty)}  {', '.join(empty)}")
print(f"boxes:                  {n_boxes}")
print(f"boxes per image (with books): {n_boxes / max(len(images) - len(empty), 1):.2f}")
print(f"most boxes in one photo: {max(per_image.values())} ({max(per_image, key=per_image.get)})")
if areas:
    small = sum(a < 0.01 for a in areas) / len(areas) * 100
    print(f"small boxes (<1% of image): {small:.1f}%")
if created:
    print(f"\ncreated {len(created)} empty label files: {', '.join(created)}")
print("\nPROBLEMS:" if problems else "\nNo problems found.")
for p in problems:
    print("  -", p)
