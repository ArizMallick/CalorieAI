from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: str

class RegisterRequest(UserBase):
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserInDB(UserBase):
    id: str
    hashed_password: str

class UserResponse(UserBase):
    id: str

class UserMeResponse(UserResponse):
    pass

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: EmailStr

class MealBase(BaseModel):
    food_name: str
    calories: float
    estimated_grams: Optional[float] = None
    protein: Optional[float] = 0
    carbs: Optional[float] = 0
    fats: Optional[float] = 0
    image_url: Optional[str] = None

class MealCreate(MealBase):
    pass

class MealResponse(MealBase):
    id: str
    user_id: str
    timestamp: datetime
    ai_confidence: Optional[float] = None
    model_version: Optional[str] = None
    status: Optional[str] = "estimated"


class EstimateResponse(MealBase):
    ai_confidence: Optional[float] = None
    model_version: Optional[str] = None


class MealCorrectionRequest(BaseModel):
    food_name: Optional[str] = None
    estimated_grams: Optional[float] = None
    calories: Optional[float] = None
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fats: Optional[float] = None


class MealCorrectionResponse(MealResponse):
    corrected_at: Optional[datetime] = None

class CalorieSummary(BaseModel):
    total_calories: float
    date: str
