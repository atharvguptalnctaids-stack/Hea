"""
HealthTrack - Pydantic Validation Schemas
Strict input validation, output serialization, and Admin Studio override contracts.
Compatible across both Pydantic v2 and v1.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# Graceful Pydantic v1 / v2 compatibility layer
try:
    from pydantic import ConfigDict
    PYDANTIC_V2 = True
except ImportError:
    PYDANTIC_V2 = False
    ConfigDict = None


class BaseSchema(BaseModel):
    if PYDANTIC_V2:
        model_config = ConfigDict(from_attributes=True)
    else:
        class Config:
            orm_mode = True


# ---------------------------------------------------------
# WATER LOG SCHEMAS
# ---------------------------------------------------------

class WaterLogCreate(BaseModel):
    amount_ml: int = Field(..., gt=0, le=5000, description="Amount of water in milliliters")
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format (defaults to today)")
    time: Optional[str] = Field(None, description="Time in HH:MM format (defaults to current time)")


class WaterLogResponse(BaseSchema):
    id: int
    date: str
    time: str
    amount_ml: int
    glasses: float


# ---------------------------------------------------------
# ACTIVITY LOG SCHEMAS
# ---------------------------------------------------------

class ActivityLogCreate(BaseModel):
    activity_type: str = Field(..., description="Running, Walking, Cycling, Gym Strength, Swimming, Yoga, Other")
    duration_min: int = Field(..., gt=0, le=1440, description="Duration of exercise in minutes")
    intensity: str = Field("Moderate", description="Intensity: Low, Moderate, High")
    steps: Optional[int] = Field(0, ge=0, description="Steps count (0 for auto-estimate)")
    notes: Optional[str] = Field("", description="Workout notes")
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format")
    time: Optional[str] = Field(None, description="Time in HH:MM format")


class ActivityLogResponse(BaseSchema):
    id: int
    date: str
    time: str
    activity_type: str
    duration_min: int
    intensity: str
    steps: int
    calories_burned: float
    notes: Optional[str] = None


# ---------------------------------------------------------
# FOOD & NUTRITION SCHEMAS
# ---------------------------------------------------------

class FoodSearchItem(BaseModel):
    food_name: str
    calories: float
    protein: float
    carbs: float
    fat: float
    serving_size: str
    source: str = "Verified DB"  # "Open Food Facts", "Verified DB", "Custom Catalog"


class FoodSearchResponse(BaseModel):
    query: str
    count: int
    source: str
    results: List[FoodSearchItem]


class FoodLogCreate(BaseModel):
    food_name: str = Field(..., min_length=1)
    meal_type: str = Field("Lunch", description="Breakfast, Lunch, Dinner, Snack")
    serving_size: str = Field("100g")
    calories: float = Field(..., ge=0.0)
    protein: float = Field(0.0, ge=0.0)
    carbs: float = Field(0.0, ge=0.0)
    fat: float = Field(0.0, ge=0.0)
    source: Optional[str] = Field("Verified DB")
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format")
    time: Optional[str] = Field(None, description="Time in HH:MM format")


class FoodLogResponse(BaseSchema):
    id: int
    date: str
    time: str
    meal_type: str
    food_name: str
    serving_size: str
    calories: float
    protein: float
    carbs: float
    fat: float
    source: str


class CustomFoodCreate(BaseModel):
    food_name: str = Field(..., min_length=2)
    serving_size: str = Field("100g")
    calories: float = Field(..., ge=0.0)
    protein: float = Field(..., ge=0.0)
    carbs: float = Field(..., ge=0.0)
    fat: float = Field(..., ge=0.0)


class CustomFoodResponse(BaseSchema):
    id: int
    food_name: str
    serving_size: str
    calories: float
    protein: float
    carbs: float
    fat: float


# ---------------------------------------------------------
# SLEEP LOG SCHEMAS
# ---------------------------------------------------------

class SleepLogCreate(BaseModel):
    bedtime: str = Field(..., description="Bedtime in HH:MM format, e.g. 23:00")
    wake_time: str = Field(..., description="Wake time in HH:MM format, e.g. 07:00")
    total_hours: Optional[float] = Field(None, gt=0.0, le=24.0)
    deep_sleep_hours: float = Field(..., ge=0.0, le=24.0)
    light_sleep_hours: float = Field(..., ge=0.0, le=24.0)
    quality_rating: int = Field(8, ge=1, le=10)
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format")


class SleepLogResponse(BaseSchema):
    id: int
    date: str
    bedtime: str
    wake_time: str
    total_hours: float
    deep_sleep_hours: float
    light_sleep_hours: float
    quality_rating: int


# ---------------------------------------------------------
# DASHBOARD SCHEMAS
# ---------------------------------------------------------

class TodayStats(BaseModel):
    date: str
    steps: int
    steps_goal: int
    steps_percentage: float
    calories_burned: float
    calories_active: float
    heart_rate_avg: int
    heart_rate_resting: int
    heart_rate_peak: int
    water_glasses: float
    water_goal_glasses: int
    water_ml: int
    sleep_hours: float
    sleep_deep: float
    sleep_light: float
    sleep_quality: int
    active_minutes: int
    challenge_joined: bool


class WeeklyActivityPoint(BaseModel):
    day: str
    date: str
    steps: int
    active_minutes: int
    calories_burned: float


class WeeklySleepPoint(BaseModel):
    day: str
    date: str
    deep_sleep_hours: float
    light_sleep_hours: float
    total_hours: float
    quality_rating: int


class MacroBreakdown(BaseModel):
    protein_g: float
    carbs_g: float
    fat_g: float
    total_calories: float


class DashboardStatsResponse(BaseModel):
    today: TodayStats
    weekly_activity: List[WeeklyActivityPoint]
    weekly_sleep: List[WeeklySleepPoint]
    macronutrients_today: MacroBreakdown


class ChallengeToggleRequest(BaseModel):
    challenge_name: str = "Weekend Walk"


class ChallengeToggleResponse(BaseModel):
    challenge_name: str
    joined: bool
    message: str


class HistoryItem(BaseModel):
    id: int
    category: str  # Food, Activity, Water, Sleep
    date: str
    time: str
    title: str
    details: str
    metric: str
    extra: Dict[str, Any] = {}


# ---------------------------------------------------------
# ADMIN & MANUAL DATA ENTRY STUDIO SCHEMAS
# ---------------------------------------------------------

class AdminKpiOverride(BaseModel):
    date: Optional[str] = Field(None, description="Target date YYYY-MM-DD (defaults to today)")
    steps: Optional[int] = Field(None, ge=0)
    steps_goal: Optional[int] = Field(None, ge=1000)
    calories_burned: Optional[float] = Field(None, ge=0.0)
    calories_active: Optional[float] = Field(None, ge=0.0)
    heart_rate_avg: Optional[int] = Field(None, ge=30, le=220)
    heart_rate_resting: Optional[int] = Field(None, ge=30, le=160)
    heart_rate_peak: Optional[int] = Field(None, ge=60, le=240)
    water_glasses: Optional[float] = Field(None, ge=0.0)
    water_ml: Optional[int] = Field(None, ge=0)
    sleep_hours: Optional[float] = Field(None, ge=0.0, le=24.0)
    sleep_deep: Optional[float] = Field(None, ge=0.0, le=12.0)
    sleep_light: Optional[float] = Field(None, ge=0.0, le=16.0)
    sleep_quality: Optional[int] = Field(None, ge=1, le=10)
    active_minutes: Optional[int] = Field(None, ge=0)
    challenge_joined: Optional[bool] = None


class SimulateSyncResponse(BaseModel):
    status: str
    message: str
    spiked_steps: int
    spiked_calories: float
    new_total_steps: int
    new_total_calories: float


class SystemStatsResponse(BaseModel):
    status: str
    timestamp: str
    table_counts: Dict[str, int]
    today_summary: Dict[str, Any]
