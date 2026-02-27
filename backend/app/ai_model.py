import io
import json
import os
from pathlib import Path

import torch
from PIL import Image
from torchvision import transforms as T
from torchvision.models import MobileNet_V2_Weights, mobilenet_v2

# Placeholder nutrition mapping used when no trained artifacts exist.
FOOD_MAPPING = {
    0: {"name": "Apple", "calories": 52, "protein": 0.3, "carbs": 14, "fats": 0.2},
    1: {"name": "Banana", "calories": 89, "protein": 1.1, "carbs": 23, "fats": 0.3},
    2: {"name": "Burger", "calories": 250, "protein": 12, "carbs": 30, "fats": 10},
    3: {"name": "Pizza", "calories": 266, "protein": 11, "carbs": 33, "fats": 10},
    4: {"name": "Salad", "calories": 150, "protein": 4, "carbs": 10, "fats": 9},
}


class CalorieEstimator:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.weights = None
        self.transform = T.Compose(
            [
                T.Resize(256),
                T.CenterCrop(224),
                T.ToTensor(),
                T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        self.model_dir = Path(os.getenv("MODEL_DIR", "backend/models"))
        self.class_names = []
        self.nutrition_map = {}
        self.model_version = "mobilenet_v2_imagenet_placeholder"
        self._load_model()

    def _load_model(self):
        classifier_path = self.model_dir / "classifier.pt"
        nutrition_path = self.model_dir / "nutrition_map.json"

        try:
            self.weights = MobileNet_V2_Weights.DEFAULT
            base_model = mobilenet_v2(weights=self.weights)
            self.transform = self.weights.transforms()
        except Exception:
            # Offline-safe fallback: use architecture without downloading pretrained weights.
            self.weights = None
            base_model = mobilenet_v2(weights=None)

        if classifier_path.exists():
            checkpoint = torch.load(classifier_path, map_location=self.device)
            num_classes = int(checkpoint["num_classes"])
            self.class_names = checkpoint.get("class_names", [])

            in_features = base_model.classifier[1].in_features
            base_model.classifier[1] = torch.nn.Linear(in_features, num_classes)
            base_model.load_state_dict(checkpoint["state_dict"])
            base_model.eval()
            base_model.to(self.device)

            self.model = base_model
            self.model_version = "mobilenet_v2_food_classifier_v1"
        else:
            self.model = base_model
            self.model.eval()
            self.model.to(self.device)

        if nutrition_path.exists():
            self.nutrition_map = json.loads(nutrition_path.read_text())

    def _predict_from_trained_artifacts(self, class_id: int, confidence: float):
        label = self.class_names[class_id]
        nutrition = self.nutrition_map.get(
            label,
            {
                "kcal_per_100g": 120.0,
                "protein_per_100g": 5.0,
                "carbs_per_100g": 15.0,
                "fats_per_100g": 4.0,
            },
        )
        estimated_grams = 150.0
        return {
            "name": label,
            "calories": round((nutrition["kcal_per_100g"] * estimated_grams) / 100, 1),
            "estimated_grams": estimated_grams,
            "protein": round((nutrition["protein_per_100g"] * estimated_grams) / 100, 1),
            "carbs": round((nutrition["carbs_per_100g"] * estimated_grams) / 100, 1),
            "fats": round((nutrition["fats_per_100g"] * estimated_grams) / 100, 1),
            "confidence": round(confidence, 4),
            "model_version": self.model_version,
        }

    def _predict_from_placeholder(self, class_id: int, confidence: float):
        class_id = class_id % len(FOOD_MAPPING)
        mapped = FOOD_MAPPING.get(
            class_id,
            {"name": "Unknown", "calories": 0, "protein": 0, "carbs": 0, "fats": 0},
        )
        estimated_grams = 150.0
        return {
            "name": mapped["name"],
            "calories": round((mapped["calories"] * estimated_grams) / 100, 1),
            "estimated_grams": estimated_grams,
            "protein": round((mapped["protein"] * estimated_grams) / 100, 1),
            "carbs": round((mapped["carbs"] * estimated_grams) / 100, 1),
            "fats": round((mapped["fats"] * estimated_grams) / 100, 1),
            "confidence": round(confidence, 4),
            "model_version": self.model_version,
        }

    def predict(self, image_bytes):
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probs = torch.softmax(output, dim=1)

        class_id = int(torch.argmax(output, dim=1).item())
        confidence = float(probs[0, class_id].item())

        if self.class_names and class_id < len(self.class_names):
            return self._predict_from_trained_artifacts(class_id, confidence)

        return self._predict_from_placeholder(class_id, confidence)


_estimator = None


def get_estimator() -> CalorieEstimator:
    global _estimator
    if _estimator is None:
        _estimator = CalorieEstimator()
    return _estimator


def get_calorie_estimation(image_bytes):
    return get_estimator().predict(image_bytes)
