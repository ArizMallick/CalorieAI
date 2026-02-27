import argparse
import csv
import random
import shutil
from pathlib import Path


def resolve_path(path_value: str, project_root: Path) -> Path:
    raw = Path(path_value)
    candidates = []
    backend_stripped = None
    if raw.is_absolute():
        candidates.append(raw)
    else:
        candidates.append((Path.cwd() / raw).resolve())
        candidates.append((project_root / raw).resolve())
        if raw.parts and raw.parts[0] == "backend":
            backend_stripped = (project_root / Path(*raw.parts[1:])).resolve()
            candidates.append(backend_stripped)

    for candidate in candidates:
        if candidate.exists():
            return candidate
    if backend_stripped is not None:
        return backend_stripped
    return candidates[0]


def collect_samples(images_root: Path):
    samples = []
    for class_dir in sorted(p for p in images_root.iterdir() if p.is_dir()):
        label = class_dir.name
        for image_path in sorted(class_dir.rglob("*")):
            if image_path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                samples.append((image_path, label))
    return samples


def split_samples(samples, val_ratio: float, test_ratio: float, seed: int):
    random.seed(seed)
    samples = samples[:]
    random.shuffle(samples)

    total = len(samples)
    test_count = int(total * test_ratio)
    val_count = int(total * val_ratio)

    test = samples[:test_count]
    val = samples[test_count:test_count + val_count]
    train = samples[test_count + val_count:]
    return train, val, test


def write_csv(output_path: Path, rows):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["image_path", "food_label", "split"])
        for path, label, split in rows:
            writer.writerow([str(path), label, split])


def materialize_split_folders(base_dir: Path, split_name: str, split_rows):
    split_root = base_dir / "splits" / split_name
    for image_path, label, _ in split_rows:
        target_dir = split_root / label
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(image_path, target_dir / image_path.name)


def main():
    parser = argparse.ArgumentParser(description="Prepare train/val/test dataset splits.")
    parser.add_argument("--images-root", default="data/raw/images", help="Root folder with class subfolders.")
    parser.add_argument("--output-dir", default="data/processed", help="Output dir for manifests/splits.")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Validation ratio.")
    parser.add_argument("--test-ratio", type=float, default=0.15, help="Test ratio.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--write-split-folders",
        action="store_true",
        help="Copy images into output_dir/splits/{train,val,test}/<class>/",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    images_root = resolve_path(args.images_root, project_root)
    output_dir = resolve_path(args.output_dir, project_root)
    if not images_root.exists():
        raise FileNotFoundError(f"Images root not found: {images_root}")

    samples = collect_samples(images_root)
    if not samples:
        raise ValueError(f"No images found under {images_root}")

    train, val, test = split_samples(samples, args.val_ratio, args.test_ratio, args.seed)
    train_rows = [(path, label, "train") for path, label in train]
    val_rows = [(path, label, "val") for path, label in val]
    test_rows = [(path, label, "test") for path, label in test]

    all_rows = train_rows + val_rows + test_rows
    write_csv(output_dir / "dataset_manifest.csv", all_rows)
    write_csv(output_dir / "train.csv", train_rows)
    write_csv(output_dir / "val.csv", val_rows)
    write_csv(output_dir / "test.csv", test_rows)

    if args.write_split_folders:
        materialize_split_folders(output_dir, "train", train_rows)
        materialize_split_folders(output_dir, "val", val_rows)
        materialize_split_folders(output_dir, "test", test_rows)

    print(f"Prepared dataset with {len(samples)} images.")
    print(f"Train: {len(train_rows)}, Val: {len(val_rows)}, Test: {len(test_rows)}")
    print(f"Wrote CSV manifests under: {output_dir}")


if __name__ == "__main__":
    main()
