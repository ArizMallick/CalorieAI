import argparse
import csv
import json
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets
from torchvision.models import MobileNet_V2_Weights, mobilenet_v2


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


def load_model(checkpoint_path: Path, device):
    checkpoint = torch.load(checkpoint_path, map_location=device)
    num_classes = int(checkpoint["num_classes"])
    class_names = checkpoint.get("class_names", [])

    weights = MobileNet_V2_Weights.DEFAULT
    model = mobilenet_v2(weights=weights)
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)
    model.load_state_dict(checkpoint["state_dict"])
    model.to(device)
    model.eval()
    return model, class_names, weights


def build_confusion_matrix(y_true, y_pred, n_classes):
    matrix = [[0 for _ in range(n_classes)] for _ in range(n_classes)]
    for t, p in zip(y_true, y_pred):
        matrix[t][p] += 1
    return matrix


def per_class_metrics(confusion, class_names):
    metrics = {}
    n_classes = len(class_names)
    for i in range(n_classes):
        tp = confusion[i][i]
        fp = sum(confusion[r][i] for r in range(n_classes) if r != i)
        fn = sum(confusion[i][c] for c in range(n_classes) if c != i)
        support = sum(confusion[i])

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        metrics[class_names[i]] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": int(support),
        }
    return metrics


def save_confusion_matrix_csv(confusion, class_names, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["true/pred"] + class_names)
        for i, row in enumerate(confusion):
            writer.writerow([class_names[i]] + row)


def main():
    parser = argparse.ArgumentParser(description="Evaluate trained classifier.")
    parser.add_argument("--data-dir", default="data/processed/splits", help="Folder with split subfolders.")
    parser.add_argument("--split", default="test", choices=["train", "val", "test"], help="Split to evaluate.")
    parser.add_argument("--model-path", default="models/classifier.pt", help="Trained model checkpoint.")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--output-dir", default="models", help="Where to write evaluation artifacts.")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    data_dir = resolve_path(args.data_dir, project_root)
    model_path = resolve_path(args.model_path, project_root)
    output_dir = resolve_path(args.output_dir, project_root)
    output_dir.mkdir(parents=True, exist_ok=True)

    eval_dir = data_dir / args.split
    if not eval_dir.exists():
        raise FileNotFoundError(f"Split directory not found: {eval_dir}")
    if not model_path.exists():
        raise FileNotFoundError(f"Model checkpoint not found: {model_path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, class_names, weights = load_model(model_path, device)
    transform = weights.transforms()
    dataset = datasets.ImageFolder(eval_dir, transform=transform)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=False, num_workers=2)

    y_true = []
    y_pred = []

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            outputs = model(images)
            preds = torch.argmax(outputs, dim=1).cpu().tolist()
            y_pred.extend(preds)
            y_true.extend(labels.tolist())

    if not y_true:
        raise ValueError(f"No images found in split: {eval_dir}")

    n_classes = len(dataset.classes)
    confusion = build_confusion_matrix(y_true, y_pred, n_classes)
    class_names = dataset.classes
    metrics_by_class = per_class_metrics(confusion, class_names)

    total = len(y_true)
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / total

    macro_f1 = sum(m["f1"] for m in metrics_by_class.values()) / len(metrics_by_class)
    weighted_f1 = (
        sum(m["f1"] * m["support"] for m in metrics_by_class.values()) / total
    )

    output = {
        "split": args.split,
        "samples": total,
        "accuracy": round(accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "per_class": metrics_by_class,
    }

    metrics_path = output_dir / f"eval_metrics_{args.split}.json"
    confusion_path = output_dir / f"confusion_matrix_{args.split}.csv"
    metrics_path.write_text(json.dumps(output, indent=2))
    save_confusion_matrix_csv(confusion, class_names, confusion_path)

    print(json.dumps(output, indent=2))
    print(f"Saved metrics to: {metrics_path}")
    print(f"Saved confusion matrix to: {confusion_path}")


if __name__ == "__main__":
    main()
