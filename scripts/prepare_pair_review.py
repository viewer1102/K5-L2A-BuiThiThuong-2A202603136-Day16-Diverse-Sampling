import csv
import random
from html import escape
from itertools import combinations
from pathlib import Path

data = Path("data")
csv_path = data / "pair_review.csv"
html_path = data / "pair_review.html"
if csv_path.exists() or html_path.exists():
    raise SystemExit("A pair review file already exists. Open the existing files.")

images = {}
for path in (data / "images").rglob("*"):
    if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
        if path.stem in images:
            raise SystemExit(f"Duplicate image ID: {path.stem}")
        images[path.stem] = path.resolve().as_uri()

rows = []
cards = []
for method in ("baseline", "proposed"):
    lines = (data / f"{method}_ids.txt").read_text(encoding="utf-8-sig").splitlines()
    ids = sorted(line.strip() for line in lines if line.strip())
    if len(ids) != 20 or len(set(ids)) != 20:
        raise SystemExit(f"{method}: expected 20 unique IDs.")
    missing = sorted(set(ids) - images.keys())
    if missing:
        raise SystemExit(f"Missing images: {', '.join(missing)}")

    pairs = random.Random(42).sample(list(combinations(ids, 2)), 20)
    for number, (left, right) in enumerate(pairs, 1):
        rows.append((method, left, right, "", "README.md"))
        cards.append(
            f"<h3>{method} {number:02d} — {escape(left)} / {escape(right)}</h3>"
            f'<img src="{escape(images[left])}" alt="{escape(left)}"> '
            f'<img src="{escape(images[right])}" alt="{escape(right)}">'
        )

with csv_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["method", "left_id", "right_id", "near_duplicate", "reference"])
    writer.writerows(rows)

html_path.write_text(
    '<!doctype html><html lang="vi"><meta charset="utf-8">'
    '<title>Day 16 — So cặp ảnh</title>'
    '<style>img{width:48%;max-height:460px;object-fit:contain;background:#eee}</style>'
    '<h1>Day 16 — So cặp ảnh</h1>' + "\n".join(cards) + "</html>",
    encoding="utf-8",
)
print(f"Ready: {len(rows)} pairs. Open {html_path} and fill {csv_path}.")