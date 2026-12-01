import csv
import random
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

ROOT = Path(__file__).resolve().parents[1]
K = 25
SEED = 42
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main():
    with (ROOT / "data_manifest.csv").open(encoding="utf-8-sig", newline="") as file:
        pool_ids = sorted(
            row["sample_id"]
            for row in csv.DictReader(file)
            if row["role"] == "pool" and row["rights_status"] == "allowed"
        )

    if len(pool_ids) < K or len(set(pool_ids)) != len(pool_ids):
        raise ValueError("Pool must contain at least 20 unique sample IDs.")

    images = {}
    for path in (ROOT / "data" / "images").rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
            if path.stem in images:
                raise ValueError(f"Duplicate image ID: {path.stem}")
            images[path.stem] = path

    missing = sorted(set(pool_ids) - images.keys())
    if missing:
        raise FileNotFoundError(f"Images missing for sample IDs: {', '.join(missing)}")

    weights = MobileNet_V3_Small_Weights.IMAGENET1K_V1
    preprocess = weights.transforms()
    model = mobilenet_v3_small(weights=weights)
    model.classifier = nn.Identity()
    model.eval()

    embeddings = []
    with torch.inference_mode():
        for start in range(0, len(pool_ids), 16):
            batch = []
            for sample_id in pool_ids[start:start + 16]:
                path = images[sample_id]
                try:
                    with Image.open(path) as image:
                        batch.append(preprocess(image.convert("RGB")))
                except OSError as error:
                    raise ValueError(f"Cannot read image: {path}") from error

            embeddings.append(model(torch.stack(batch)))
            print(f"Embedded {start + len(batch)}/{len(pool_ids)} images")

    vectors = torch.nn.functional.normalize(torch.cat(embeddings), dim=1)
    nearest_distance = torch.full((len(pool_ids),), float("inf"))
    selected = []
    next_index = random.Random(SEED).randrange(len(pool_ids))

    for _ in range(K):
        selected.append(next_index)
        distance = 1 - vectors @ vectors[next_index]
        nearest_distance = torch.minimum(nearest_distance, distance)
        nearest_distance[selected] = -float("inf")
        next_index = int(nearest_distance.argmax())

    output = ROOT / "data" / "proposed_k25_seed42_ids.txt"
    output.write_text(
        "\n".join(pool_ids[index] for index in selected) + "\n",
        encoding="utf-8",
    )
    print(f"Proposed: {len(selected)} / {len(pool_ids)} images")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()