"""
Make the test photos smaller so the repository can be pushed to GitHub.

Each photo is resized so its longest side is MAX_SIDE pixels (aspect ratio kept).
YOLO labels are fractions of the width/height (0..1), so they stay correct.
EXIF metadata (date, phone model) is kept. GPS was already removed by prepare_photos.py.

Usage (from the repo folder):
    python src/resize_test_images.py data/test/images 1920
"""
import sys
from pathlib import Path
from PIL import Image

folder, max_side = Path(sys.argv[1]), int(sys.argv[2])
before = after = 0
for p in sorted(folder.glob("*.jpg")):
    before += p.stat().st_size
    with Image.open(p) as img:
        exif = img.info.get("exif", b"")
        w, h = img.size
        if max(w, h) > max_side:
            scale = max_side / max(w, h)
            img = img.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
            img.save(p, "JPEG", quality=92, exif=exif)
    after += p.stat().st_size
    print(f"{p.name}: {w}x{h} -> {Image.open(p).size[0]}x{Image.open(p).size[1]}")
print(f"\ntotal size: {before/1e6:.0f} MB -> {after/1e6:.0f} MB")
