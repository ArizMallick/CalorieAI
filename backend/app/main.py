from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from .models import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
    UserMeResponse,
    EstimateResponse,
    MealCorrectionRequest,
)
from .auth import get_password_hash, verify_password, create_access_token, get_current_user_payload
from .database import db, check_db_connection
from .db_init import setup_database_hardening
from .ai_model import get_calorie_estimation
from datetime import datetime
from pymongo.errors import DuplicateKeyError
from contextlib import asynccontextmanager
import os
import logging
import uuid

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
logger = logging.getLogger(__name__)


def error_detail(code: str, message: str, details: dict = None):
    payload = {"code": code, "message": message}
    if details:
        payload["details"] = details
    return payload


def serialize_mongo_doc(doc: dict):
    if not isinstance(doc, dict):
        return doc
    clean = dict(doc)
    if "_id" in clean:
        clean["_id"] = str(clean["_id"])
    return clean


def get_cors_origins():
    raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    )
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_init_ok = True
    app.state.db_init_error = None
    try:
        await setup_database_hardening(db)
    except Exception as exc:
        app.state.db_init_ok = False
        app.state.db_init_error = str(exc)
        logger.exception("Database initialization failed at startup: %s", exc)
    yield


app = FastAPI(title="AI Calorie Tracker API", lifespan=lifespan)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

@app.get("/")
async def root():
    return {"message": "Welcome to AI Calorie Tracker API"}


@app.get("/me", response_model=UserMeResponse)
async def get_me(current_user: dict = Depends(get_current_user_payload)):
    db_user = await db.users.find_one({"id": current_user["id"]})
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail("USER_NOT_FOUND", "Authenticated user was not found"),
        )

    return {
        "id": db_user["id"],
        "email": db_user["email"],
        "full_name": db_user["full_name"],
    }

# Auth Routes
@app.post("/register", response_model=UserResponse)
async def register(user: RegisterRequest):
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail("EMAIL_EXISTS", "Email already registered"),
        )
    
    user_dict = user.model_dump()
    user_dict["hashed_password"] = get_password_hash(user_dict.pop("password"))
    user_dict["id"] = str(uuid.uuid4())
    
    try:
        await db.users.insert_one(user_dict)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail("EMAIL_EXISTS", "Email already registered"),
        )
    return user_dict

@app.post("/login", response_model=TokenResponse)
async def login(user: LoginRequest):
    db_user = await db.users.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail("INVALID_CREDENTIALS", "Invalid email or password"),
        )
    
    token = create_access_token({"sub": db_user["email"], "id": db_user["id"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": db_user["id"],
        "email": db_user["email"],
    }

# Meal Routes
@app.post("/estimate-and-log")
async def estimate_and_log(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user_payload),
):
    try:
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=error_detail(
                    "INVALID_FILE_TYPE",
                    "Unsupported image type",
                    {"allowed_types": sorted(ALLOWED_IMAGE_TYPES)},
                ),
            )

        contents = await file.read()
        if len(contents) > MAX_UPLOAD_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=error_detail(
                    "FILE_TOO_LARGE",
                    "Image exceeds size limit",
                    {"max_bytes": MAX_UPLOAD_SIZE_BYTES},
                ),
            )

        try:
            estimation = get_calorie_estimation(contents)
        except Exception as e:
            print(f"AI Estimation Error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=error_detail("AI_PREDICTION_FAILED", "AI prediction failed"),
            )
        
        meal = {
            "id": str(uuid.uuid4()),
            "user_id": current_user["id"],
            "food_name": estimation["name"],
            "calories": estimation["calories"],
            "estimated_grams": estimation.get("estimated_grams"),
            "ai_confidence": estimation.get("confidence"),
            "model_version": estimation.get("model_version"),
            "status": "estimated",
            "timestamp": datetime.utcnow(),
            "protein": estimation.get("protein", 0),
            "carbs": estimation.get("carbs", 0),
            "fats": estimation.get("fats", 0),
        }
        
        try:
            await db.meals.insert_one(meal)
        except Exception as e:
            print(f"Database Error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=error_detail("DATABASE_ERROR", "Database operation failed"),
            )
            
        return serialize_mongo_doc(meal)
    except HTTPException:
        raise
    except Exception as e:
        print(f"General Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail("UNKNOWN_ERROR", "Unexpected server error"),
        )


@app.post("/estimate", response_model=EstimateResponse)
async def estimate_only(file: UploadFile = File(...), current_user: dict = Depends(get_current_user_payload)):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=error_detail(
                "INVALID_FILE_TYPE",
                "Unsupported image type",
                {"allowed_types": sorted(ALLOWED_IMAGE_TYPES)},
            ),
        )

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=error_detail(
                "FILE_TOO_LARGE",
                "Image exceeds size limit",
                {"max_bytes": MAX_UPLOAD_SIZE_BYTES},
            ),
        )

    try:
        estimation = get_calorie_estimation(contents)
    except Exception as exc:
        logger.exception("Estimate-only failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail("AI_PREDICTION_FAILED", "AI prediction failed"),
        )

    return {
        "food_name": estimation["name"],
        "calories": estimation["calories"],
        "estimated_grams": estimation.get("estimated_grams"),
        "protein": estimation.get("protein", 0),
        "carbs": estimation.get("carbs", 0),
        "fats": estimation.get("fats", 0),
        "ai_confidence": estimation.get("confidence"),
        "model_version": estimation.get("model_version"),
    }

@app.get("/summary/me")
async def get_summary(current_user: dict = Depends(get_current_user_payload)):
    # Simplified summary: return total calories for the last 7 days
    meals = await db.meals.find({"user_id": current_user["id"]}).to_list(100)
    total = sum(m["calories"] for m in meals)
    return {"total_calories": total, "meal_count": len(meals)}


@app.patch("/meals/{meal_id}/correction")
async def correct_meal(
    meal_id: str,
    correction: MealCorrectionRequest,
    current_user: dict = Depends(get_current_user_payload),
):
    existing = await db.meals.find_one({"id": meal_id, "user_id": current_user["id"]})
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail("MEAL_NOT_FOUND", "Meal not found for current user"),
        )

    update_fields = {
        key: value
        for key, value in correction.model_dump().items()
        if value is not None
    }
    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail("NO_UPDATES", "No correction fields provided"),
        )

    update_fields["status"] = "corrected"
    update_fields["corrected_at"] = datetime.utcnow()
    await db.meals.update_one({"id": meal_id, "user_id": current_user["id"]}, {"$set": update_fields})

    updated = await db.meals.find_one({"id": meal_id, "user_id": current_user["id"]})
    return serialize_mongo_doc(updated)


@app.get("/health/db")
async def db_health():
    ok = await check_db_connection()
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=error_detail("DB_UNAVAILABLE", "Database ping failed"),
        )
    return {
        "status": "ok",
        "db_init_ok": getattr(app.state, "db_init_ok", True),
        "db_init_error": getattr(app.state, "db_init_error", None),
    }
