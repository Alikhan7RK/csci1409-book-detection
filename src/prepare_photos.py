"""
Prepare my own phone photos for the test set.

For every photo in INPUT_DIR (HEIC, JPG, JPEG or PNG):
  1. open it (HEIC is supported through pillow-heif);
  2. rotate it the way the phone showed it (EXIF orientation), so boxes are drawn on the right image;
  3. remove the GPS location from the metadata (privacy) -- date and phone model are kept;
  4. save it as JPG with a new name test_001.jpg, test_002.jpg, ... (sorted by the time it was taken).

It also writes photo_list.csv: new name -> original name, date taken, phone model.
The original files are NOT changed.

Usage (Windows PowerShell, from the repo folder):
    pip install pillow pillow-heif
    python src/prepare_photos.py "C:/path/to/my_photos" data/test/images
"""
import csv
import sys
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()          # lets Pillow open .heic files

EXTENSIONS = {".heic", ".heif", ".jpg", ".jpeg", ".png"}
EXIF_IFD = 0x8769               # sub-block with DateTimeOriginal
GPS_IFD = 0x8825                # sub-block with the GPS location
ORIENTATION = 0x0112
MODEL = 0x0110
DATETIME_ORIGINAL = 0x9003


def read_info(path):
    """Return (date taken, phone model) from the EXIF metadata."""
    with Image.open(path) as img:
        exif = img.getexif()
        date = exif.get_ifd(EXIF_IFD).get(DATETIME_ORIGINAL) or exif.get(0x0132) or ""
        model = exif.get(MODEL, "")
    return str(date), str(model)


def main(input_dir, output_dir):
    input_dir, output_dir = Path(input_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    files = [p for p in input_dir.iterdir() if p.suffix.lower() in EXTENSIONS]
    if not files:
        sys.exit(f"No photos found in {input_dir}")

    # sort by the time the photo was taken (then by file name)
    files = sorted(files, key=lambda p: (read_info(p)[0], p.name))

    rows, had_gps = [], 0
    for i, src in enumerate(files, start=1):
        new_name = f"test_{i:03d}.jpg"
        with Image.open(src) as img:
            exif = img.getexif()
            exif.get_ifd(EXIF_IFD)               # load the date block so it is saved again

            if GPS_IFD in exif:                  # remove location
                del exif[GPS_IFD]
                had_gps += 1

            img = ImageOps.exif_transpose(img)   # apply rotation to the pixels
            exif[ORIENTATION] = 1                # ...so the file no longer needs a rotation flag

            img.convert("RGB").save(output_dir / new_name, "JPEG",
                                    quality=95, exif=exif.tobytes())

        date, model = read_info(src)
        rows.append([new_name, src.name, date, model])
        print(f"{src.name:>20} -> {new_name}   {date}   {model}")

    with open(output_dir.parent / "photo_list.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "original_name", "date_taken", "phone_model"])
        writer.writerows(rows)

    print(f"\nDone: {len(rows)} photos saved to {output_dir}")
    print(f"GPS removed from {had_gps} photos")
    print(f"List written to {output_dir.parent / 'photo_list.csv'}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Usage: python src/prepare_photos.py "<folder with phone photos>" data/test/images')
    main(sys.argv[1], sys.argv[2])
