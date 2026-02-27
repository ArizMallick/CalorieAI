# Functional Implementation Plan (Current Codebase)

## 1) Model Training Order (Recommended)

1. **Food Classifier (first)**
   - Base model: `efficientnet_b0` or `mobilenet_v3_large`.
   - Target output: `food_name` class probabilities.
   - Reason: class prediction is prerequisite for nutrition lookup.

2. **Portion Estimator (second)**
   - Start simple: image regression model for `estimated_grams`.
   - Upgrade later: segmentation + volume estimation (or depth input).
   - Target output: grams for detected meal.

3. **Calorie/Macro Calculator (rule-based first, model later)**
   - Rule-based now: `kcal = grams * kcal_per_100g / 100`.
   - Same for protein/carbs/fats.
   - Later: train direct multi-task regression if enough corrected data.

## 2) Dataset Strategy

Use this structure:

```text
backend/
  data/
    raw/
      images/
      labels/
    processed/
      train.csv
      val.csv
      test.csv
    nutrition/
      food_nutrition.csv
```

### Required columns for training metadata CSV
- `image_path`
- `food_label`
- `estimated_grams` (ground truth if available)
- `calories`
- `protein`
- `carbs`
- `fats`
- `split` (`train|val|test`)

### Suggested data sources
- Food classification: Food-101 / UECFood
- Portion + nutrition: Nutrition5k
- Nutrient reference: USDA FoodData Central

## 3) Current API Integration Plan

### Already available in backend
- `POST /estimate` (estimate only, no DB write)
- `POST /estimate-and-log` (estimate and persist)
- `PATCH /meals/{meal_id}/correction` (user-corrected labels/grams/macros)
- `GET /summary/me`

### Next endpoint additions
1. `GET /meals/me?from=&to=`: meal history and analytics range filters.
2. `POST /training-feedback`: store high-quality corrected samples for retraining.
3. `GET /models/active`: expose active model version + metrics.

## 4) Database Schema Changes (Implemented + Next)

### Implemented fields on meals
- `food_name`
- `calories`
- `estimated_grams`
- `protein`, `carbs`, `fats`
- `ai_confidence`
- `model_version`
- `status` (`estimated|corrected`)
- `corrected_at`
- `timestamp`

### Next schema additions
- `image_storage_key` (if storing uploads externally)
- `user_feedback_score` (quality rating)
- `is_training_eligible` (bool after validation)

## 5) Training-to-Production Lifecycle

1. Collect logged meals and corrected meals.
2. Build training dataset from corrected meals first.
3. Train classifier + portion model offline.
4. Save artifacts:
   - `backend/models/food_classifier.pt`
   - `backend/models/portion_estimator.pt`
   - `backend/models/label_map.json`
5. Register model metadata (version, date, metrics).
6. Deploy model and set active version.
7. Monitor:
   - correction rate
   - average confidence
   - calorie error against corrected entries

## 6) Minimal Milestones

### Milestone A (1-2 weeks)
- Classifier training pipeline.
- Replace placeholder class mapping with trained label map.

### Milestone B (1-2 weeks)
- Portion estimator baseline.
- Nutrition lookup from USDA mapping.

### Milestone C (ongoing)
- Feedback retraining pipeline with corrected meals.
- Model registry/versioned rollout.

## 7) What To Build Next In Code

1. Add `backend/training/` package:
   - `prepare_dataset.py`
   - `train_classifier.py`
   - `train_portion.py`
   - `evaluate.py`
2. Add `backend/models/` artifact loading from disk/env.
3. Add cron or scheduled job for retraining candidate export.
