import argparse
import json
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights


def build_loaders(data_dir: Path, batch_size: int):
    weights = MobileNet_V2_Weights.DEFAULT
    transform = weights.transforms()

    train_ds = datasets.ImageFolder(data_dir / "train", transform=transform)
    val_ds = datasets.ImageFolder(data_dir / "val", transform=transform)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2)
    return train_loader, val_loader, train_ds.classes


def train_one_epoch(model, loader, loss_fn, optimizer, device):
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = loss_fn(outputs, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item() * images.size(0)
        preds = outputs.argmax(dim=1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

    return total_loss / max(total, 1), correct / max(total, 1)


@torch.no_grad()
def evaluate(model, loader, loss_fn, device):
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)
        outputs = model(images)
        loss = loss_fn(outputs, labels)

        total_loss += loss.item() * images.size(0)
        preds = outputs.argmax(dim=1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

    return total_loss / max(total, 1), correct / max(total, 1)


def default_nutrition_map(class_names):
    data = {}
    for label in class_names:
        data[label] = {
            "kcal_per_100g": 120.0,
            "protein_per_100g": 5.0,
            "carbs_per_100g": 15.0,
            "fats_per_100g": 4.0,
        }
    return data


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


def main():
    parser = argparse.ArgumentParser(description="Train food classifier and export artifacts.")
    parser.add_argument("--data-dir", default="data/processed/splits", help="Folder with train/val subfolders.")
    parser.add_argument("--output-dir", default="models", help="Where to save model artifacts.")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    data_dir = resolve_path(args.data_dir, project_root)
    output_dir = resolve_path(args.output_dir, project_root)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not (data_dir / "train").exists() or not (data_dir / "val").exists():
        raise FileNotFoundError(
            f"Expected split folders under {data_dir}. "
            "Run prepare_dataset.py with --write-split-folders first."
        )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader, val_loader, class_names = build_loaders(data_dir, args.batch_size)
    num_classes = len(class_names)
    if num_classes < 2:
        raise ValueError("Need at least 2 classes to train classifier.")

    weights = MobileNet_V2_Weights.DEFAULT
    model = mobilenet_v2(weights=weights)
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)
    model = model.to(device)

    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    best_val_acc = 0.0
    best_state = None
    for epoch in range(args.epochs):
        train_loss, train_acc = train_one_epoch(model, train_loader, loss_fn, optimizer, device)
        val_loss, val_acc = evaluate(model, val_loader, loss_fn, device)
        print(
            f"Epoch {epoch + 1}/{args.epochs} "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.4f}"
        )
        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            best_state = model.state_dict()

    checkpoint = {
        "state_dict": best_state if best_state is not None else model.state_dict(),
        "num_classes": num_classes,
        "class_names": class_names,
        "weights": "MobileNet_V2_Weights.DEFAULT",
        "model_name": "mobilenet_v2",
    }
    torch.save(checkpoint, output_dir / "classifier.pt")

    label_map = {str(idx): label for idx, label in enumerate(class_names)}
    (output_dir / "label_map.json").write_text(json.dumps(label_map, indent=2))
    (output_dir / "nutrition_map.json").write_text(
        json.dumps(default_nutrition_map(class_names), indent=2)
    )

    print(f"Saved model to: {output_dir / 'classifier.pt'}")
    print(f"Saved label map to: {output_dir / 'label_map.json'}")
    print(f"Saved nutrition map template to: {output_dir / 'nutrition_map.json'}")


if __name__ == "__main__":
    main()
