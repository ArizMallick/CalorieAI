import torch
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights
from PIL import Image
import io

# Mock food database (class_id -> {name, calories})
# In a real app, this would be a much larger mapping
FOOD_MAPPING = {
    0: {"name": "Apple", "calories": 52},
    1: {"name": "Banana", "calories": 89},
    2: {"name": "Burger", "calories": 250},
    3: {"name": "Pizza", "calories": 266},
    4: {"name": "Salad", "calories": 150},
    # ... more mappings
}

class CalorieEstimator:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.weights = MobileNet_V2_Weights.DEFAULT
        # Load a pretrained model (placeholder until a food-specific model is integrated)
        self.model = mobilenet_v2(weights=self.weights)
        # In a real scenario, we would replace the head and fine-tune on food dataset
        self.model.eval()
        self.model.to(self.device)
        self.transform = self.weights.transforms()
        self.model_version = "mobilenet_v2_imagenet_placeholder"

    def predict(self, image_bytes):
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            output = self.model(input_tensor)
            probs = torch.softmax(output, dim=1)
            
        # For demonstration, map the top prediction to our food mapping
        _, predicted = torch.max(output, 1)
        class_id = predicted.item() % len(FOOD_MAPPING) # Simplified mapping

        mapped = FOOD_MAPPING.get(class_id, {"name": "Unknown", "calories": 0})
        return {
            "name": mapped["name"],
            "calories": mapped["calories"],
            "confidence": round(float(probs[0, predicted.item()].item()), 4),
            "model_version": self.model_version,
        }

_estimator = None


def get_estimator() -> CalorieEstimator:
    global _estimator
    if _estimator is None:
        _estimator = CalorieEstimator()
    return _estimator


def get_calorie_estimation(image_bytes):
    return get_estimator().predict(image_bytes)
