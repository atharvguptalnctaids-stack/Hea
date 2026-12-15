"""
HealthTrack - FastAPI Backend Service
High-performance REST API handling health calculations, MET energy expenditure,
Open Food Facts integration with offline fallback, and Admin Manual Entry Studio overrides.
"""

import datetime
import random
from typing import List, Optional
import requests
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import (
    get_db,
    init_db,
    reseed_database,
    clear_all_tables,
    DailyMetric,
    WaterLog,
    ActivityLog,
    FoodLog,
    SleepLog,
    CustomFoodCatalog,
)
from schemas import (
    WaterLogCreate,
    WaterLogResponse,
    ActivityLogCreate,
    ActivityLogResponse,
    FoodLogCreate,
    FoodLogResponse,
    CustomFoodCreate,
    CustomFoodResponse,
    SleepLogCreate,
    SleepLogResponse,
    FoodSearchResponse,
    FoodSearchItem,
    ChallengeToggleRequest,
    ChallengeToggleResponse,
    DashboardStatsResponse,
    TodayStats,
    WeeklyActivityPoint,
    WeeklySleepPoint,
    MacroBreakdown,
    HistoryItem,
    AdminKpiOverride,
    SimulateSyncResponse,
    SystemStatsResponse,
)

# Initialize FastAPI App
app = FastAPI(
    title="HealthTrack API",
    version="1.0.0",
    description="Health & Fitness Tracking Engine with Admin Studio & MET Calculations",
)

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """Ensure database schema is established and seeded with 14 days of rich demo data."""
    init_db()


# ---------------------------------------------------------
# MET (METABOLIC EQUIVALENT OF TASK) ENGINE
# ---------------------------------------------------------

MET_TABLE = {
    "Running": {"Low": 7.0, "Moderate": 9.8, "High": 12.0},
    "Walking": {"Low": 2.8, "Moderate": 3.8, "High": 5.0},
    "Cycling": {"Low": 5.5, "Moderate": 7.5, "High": 10.0},
    "Gym Strength": {"Low": 3.5, "Moderate": 5.0, "High": 6.5},
    "Swimming": {"Low": 5.8, "Moderate": 8.0, "High": 10.0},
    "Yoga": {"Low": 2.5, "Moderate": 3.3, "High": 4.0},
    "Other": {"Low": 3.0, "Moderate": 5.0, "High": 7.0},
}


def calculate_met_calories(
    activity_type: str,
    duration_min: int,
    intensity: str = "Moderate",
    body_weight_kg: float = 70.0,
) -> float:
    """Calculates active caloric expenditure using MET standard formula."""
    activity_dict = MET_TABLE.get(activity_type, MET_TABLE["Other"])
    met_val = activity_dict.get(intensity, 5.0)
    calories = met_val * body_weight_kg * (duration_min / 60.0)
    return round(calories, 1)


def estimate_steps(activity_type: str, duration_min: int) -> int:
    """Estimates steps if not explicitly entered."""
    cadence = {
        "Running": 150,
        "Walking": 110,
        "Gym Strength": 30,
        "Cycling": 0,
        "Swimming": 0,
        "Yoga": 0,
    }
    rate = cadence.get(activity_type, 0)
    return int(rate * duration_min)


# ---------------------------------------------------------
# COMPREHENSIVE FALLBACK FOOD DATABASE (32+ VERIFIED ITEMS)
# ---------------------------------------------------------

FALLBACK_FOODS = [
    {"food_name": "Rolled Oats", "calories": 389.0, "protein": 16.9, "carbs": 66.3, "fat": 6.9, "serving_size": "100g (uncooked)"},
    {"food_name": "Paneer (Cottage Cheese)", "calories": 265.0, "protein": 18.3, "carbs": 3.4, "fat": 20.8, "serving_size": "100g"},
    {"food_name": "Chicken Breast (Grilled)", "calories": 165.0, "protein": 31.0, "carbs": 0.0, "fat": 3.6, "serving_size": "100g"},
    {"food_name": "Banana", "calories": 89.0, "protein": 1.1, "carbs": 22.8, "fat": 0.3, "serving_size": "1 medium (118g)"},
    {"food_name": "White Basmati Rice (Cooked)", "calories": 130.0, "protein": 2.7, "carbs": 28.2, "fat": 0.3, "serving_size": "100g"},
    {"food_name": "Brown Rice (Cooked)", "calories": 112.0, "protein": 2.6, "carbs": 23.5, "fat": 0.9, "serving_size": "100g"},
    {"food_name": "Yellow Dal Tadka", "calories": 120.0, "protein": 7.0, "carbs": 17.5, "fat": 2.5, "serving_size": "1 bowl (150g)"},
    {"food_name": "Whole Boiled Egg", "calories": 155.0, "protein": 13.0, "carbs": 1.1, "fat": 11.0, "serving_size": "2 large (100g)"},
    {"food_name": "Egg Whites", "calories": 52.0, "protein": 11.0, "carbs": 0.7, "fat": 0.2, "serving_size": "3 egg whites (100g)"},
    {"food_name": "Fresh Apple", "calories": 52.0, "protein": 0.3, "carbs": 13.8, "fat": 0.2, "serving_size": "1 medium (182g)"},
    {"food_name": "Whey Protein Isolate", "calories": 370.0, "protein": 80.0, "carbs": 4.0, "fat": 3.0, "serving_size": "30g scoop (scaled/100g)"},
    {"food_name": "Whole Wheat Roti / Chapati", "calories": 297.0, "protein": 11.0, "carbs": 60.0, "fat": 3.5, "serving_size": "2 rotis (70g)"},
    {"food_name": "Greek Yogurt (Plain)", "calories": 59.0, "protein": 10.0, "carbs": 3.6, "fat": 0.4, "serving_size": "100g"},
    {"food_name": "Almonds (Raw)", "calories": 579.0, "protein": 21.2, "carbs": 21.6, "fat": 49.9, "serving_size": "1 handful (28g)"},
    {"food_name": "Peanut Butter (Natural)", "calories": 588.0, "protein": 25.0, "carbs": 20.0, "fat": 50.0, "serving_size": "2 tbsp (32g)"},
    {"food_name": "Salmon Fillet (Baked)", "calories": 208.0, "protein": 20.0, "carbs": 0.0, "fat": 13.0, "serving_size": "100g"},
    {"food_name": "Tofu (Firm)", "calories": 83.0, "protein": 10.0, "carbs": 2.0, "fat": 5.0, "serving_size": "100g"},
    {"food_name": "Chana Masala (Chickpeas)", "calories": 164.0, "protein": 8.9, "carbs": 27.4, "fat": 2.6, "serving_size": "1 bowl (150g)"},
    {"food_name": "Sweet Potato (Boiled)", "calories": 86.0, "protein": 1.6, "carbs": 20.1, "fat": 0.1, "serving_size": "1 medium (130g)"},
    {"food_name": "Cow Milk (Whole 3.25%)", "calories": 61.0, "protein": 3.2, "carbs": 4.8, "fat": 3.3, "serving_size": "1 glass (240ml)"},
    {"food_name": "Avocado", "calories": 160.0, "protein": 2.0, "carbs": 8.5, "fat": 14.7, "serving_size": "1/2 avocado (100g)"},
    {"food_name": "Steamed Broccoli", "calories": 35.0, "protein": 2.4, "carbs": 7.2, "fat": 0.4, "serving_size": "1 cup (90g)"},
    {"food_name": "Rajma Curry (Red Kidney Beans)", "calories": 140.0, "protein": 8.5, "carbs": 22.0, "fat": 2.2, "serving_size": "1 bowl (150g)"},
    {"food_name": "Steamed Idli", "calories": 130.0, "protein": 4.0, "carbs": 28.0, "fat": 0.5, "serving_size": "2 idlis (100g)"},
    {"food_name": "Plain Dosa", "calories": 168.0, "protein": 3.9, "carbs": 29.0, "fat": 3.7, "serving_size": "1 small dosa (80g)"},
    {"food_name": "Poha (Flattened Rice)", "calories": 130.0, "protein": 2.6, "carbs": 28.0, "fat": 2.4, "serving_size": "1 plate (150g)"},
    {"food_name": "Chicken Biryani", "calories": 180.0, "protein": 9.5, "carbs": 22.0, "fat": 6.0, "serving_size": "1 plate (250g)"},
    {"food_name": "Mixed Green Salad", "calories": 20.0, "protein": 1.2, "carbs": 3.5, "fat": 0.2, "serving_size": "1 bowl (100g)"},
    {"food_name": "Moong Dal Khichdi", "calories": 125.0, "protein": 4.8, "carbs": 23.0, "fat": 1.8, "serving_size": "1 bowl (180g)"},
    {"food_name": "Chia Seeds", "calories": 486.0, "protein": 16.5, "carbs": 42.1, "fat": 30.7, "serving_size": "1 tbsp (15g)"},
    {"food_name": "Spinach (Palak)", "calories": 23.0, "protein": 2.9, "carbs": 3.6, "fat": 0.4, "serving_size": "1 cup (100g)"},
    {"food_name": "Samosa (Potato & Peas)", "calories": 262.0, "protein": 3.5, "carbs": 32.0, "fat": 14.0, "serving_size": "1 pc (100g)"},
]


# ---------------------------------------------------------
# SYSTEM & HEALTH ENDPOINTS
# ---------------------------------------------------------

@app.get("/health", tags=["System"])
def health_check():
    """Liveness probe verifying backend responsiveness."""
    return {
        "status": "healthy",
        "service": "HealthTrack API",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


# ---------------------------------------------------------
# FOOD TRACKER & EXTERNAL API INTEGRATION
# ---------------------------------------------------------

@app.get("/api/food/search", response_model=FoodSearchResponse, tags=["Nutrition"])
def search_food(
    query: str = Query(..., min_length=1, description="Food or dish name"),
    db: Session = Depends(get_db),
):
    """
    Search pipeline:
    1. Check Custom Food Catalog in SQLite.
    2. Try live Open Food Facts API (2.5s timeout).
    3. Fallback to 32+ item verified local dictionary.
    """
    clean_query = query.strip().lower()
    results: List[FoodSearchItem] = []
    source_used = "Open Food Facts"

    # Step 1: Check Custom Food Catalog (Admin additions)
    custom_items = db.query(CustomFoodCatalog).all()
    for ci in custom_items:
        if clean_query in ci.food_name.lower():
            results.append(
                FoodSearchItem(
                    food_name=ci.food_name,
                    calories=ci.calories,
                    protein=ci.protein,
                    carbs=ci.carbs,
                    fat=ci.fat,
                    serving_size=ci.serving_size,
                    source="Custom Catalog",
                )
            )

    # Step 2: Try Open Food Facts API
    try:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
        params = {
            "search_terms": clean_query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 6,
        }
        headers = {"User-Agent": "HealthTrack-Vitality/1.0 (contact@healthtrack.edu)"}
        resp = requests.get(url, params=params, headers=headers, timeout=2.5)

        if resp.status_code == 200:
            data = resp.json()
            products = data.get("products", [])
            for p in products:
                name = p.get("product_name") or p.get("product_name_en")
                if not name:
                    continue
                nutriments = p.get("nutriments", {})
                kcal = (
                    nutriments.get("energy-kcal_100g")
                    or nutriments.get("energy-kcal")
                    or nutriments.get("energy-kcal_value")
                    or 0.0
                )
                protein = nutriments.get("proteins_100g") or nutriments.get("proteins") or 0.0
                carbs = nutriments.get("carbohydrates_100g") or nutriments.get("carbohydrates") or 0.0
                fat = nutriments.get("fat_100g") or nutriments.get("fat") or 0.0
                serving = p.get("serving_size") or "100g"

                if kcal > 0 or protein > 0 or carbs > 0 or fat > 0:
                    results.append(
                        FoodSearchItem(
                            food_name=name.strip().title(),
                            calories=round(float(kcal), 1),
                            protein=round(float(protein), 1),
                            carbs=round(float(carbs), 1),
                            fat=round(float(fat), 1),
                            serving_size=str(serving),
                            source="Open Food Facts",
                        )
                    )
    except Exception:
        pass

    # Step 3: Local Fallback matching
    if not results:
        source_used = "Verified DB"
        matched = [
            item for item in FALLBACK_FOODS
            if clean_query in item["food_name"].lower()
        ]

        if not matched:
            tokens = clean_query.split()
            matched = [
                item for item in FALLBACK_FOODS
                if any(tok in item["food_name"].lower() for tok in tokens)
            ]

        if not matched:
            matched = FALLBACK_FOODS[:4]

        for m in matched[:6]:
            results.append(
                FoodSearchItem(
                    food_name=m["food_name"],
                    calories=m["calories"],
                    protein=m["protein"],
                    carbs=m["carbs"],
                    fat=m["fat"],
                    serving_size=m["serving_size"],
                    source="Verified DB",
                )
            )

    return FoodSearchResponse(
        query=query,
        count=len(results),
        source=source_used,
        results=results,
    )


@app.post("/api/food/log", response_model=FoodLogResponse, tags=["Nutrition"])
def log_food(item: FoodLogCreate, db: Session = Depends(get_db)):
    """Log a meal."""
    log_date = item.date or datetime.date.today().strftime("%Y-%m-%d")
    log_time = item.time or datetime.datetime.now().strftime("%H:%M")

    record = FoodLog(
        date=log_date,
        time=log_time,
        meal_type=item.meal_type,
        food_name=item.food_name,
        serving_size=item.serving_size,
        calories=item.calories,
        protein=item.protein,
        carbs=item.carbs,
        fat=item.fat,
        source=item.source or "Verified DB",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/food/logs", response_model=List[FoodLogResponse], tags=["Nutrition"])
def get_food_logs(date: Optional[str] = None, db: Session = Depends(get_db)):
    """Fetch food logs."""
    query = db.query(FoodLog)
    if date:
        query = query.filter(FoodLog.date == date)
    return query.order_by(desc(FoodLog.id)).all()


@app.delete("/api/food/logs/{log_id}", tags=["Nutrition"])
def delete_food_log(log_id: int, db: Session = Depends(get_db)):
    """Delete a food log entry."""
    entry = db.query(FoodLog).filter(FoodLog.id == log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Food log not found")
    db.delete(entry)
    db.commit()
    return {"message": "Food log deleted successfully", "id": log_id}


# ---------------------------------------------------------
# WATER TRACKER
# ---------------------------------------------------------

@app.post("/api/water/log", response_model=WaterLogResponse, tags=["Hydration"])
def log_water(item: WaterLogCreate, db: Session = Depends(get_db)):
    """Log water intake in ml."""
    log_date = item.date or datetime.date.today().strftime("%Y-%m-%d")
    log_time = item.time or datetime.datetime.now().strftime("%H:%M")
    glasses = round(item.amount_ml / 250.0, 2)

    record = WaterLog(
        date=log_date,
        time=log_time,
        amount_ml=item.amount_ml,
        glasses=glasses,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/water/logs", response_model=List[WaterLogResponse], tags=["Hydration"])
def get_water_logs(date: Optional[str] = None, db: Session = Depends(get_db)):
    """Fetch water logs."""
    query = db.query(WaterLog)
    if date:
        query = query.filter(WaterLog.date == date)
    return query.order_by(desc(WaterLog.id)).all()


@app.delete("/api/water/logs/{log_id}", tags=["Hydration"])
def delete_water_log(log_id: int, db: Session = Depends(get_db)):
    """Delete a water log entry."""
    entry = db.query(WaterLog).filter(WaterLog.id == log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Water log not found")
    db.delete(entry)
    db.commit()
    return {"message": "Water log deleted successfully", "id": log_id}


# ---------------------------------------------------------
# ACTIVITY TRACKER
# ---------------------------------------------------------

@app.post("/api/activity/log", response_model=ActivityLogResponse, tags=["Activity"])
def log_activity(item: ActivityLogCreate, db: Session = Depends(get_db)):
    """Log workout with automatic MET calorie calculation and step addition."""
    log_date = item.date or datetime.date.today().strftime("%Y-%m-%d")
    log_time = item.time or datetime.datetime.now().strftime("%H:%M")

    calories_burned = calculate_met_calories(
        activity_type=item.activity_type,
        duration_min=item.duration_min,
        intensity=item.intensity,
    )

    steps = item.steps if (item.steps and item.steps > 0) else estimate_steps(item.activity_type, item.duration_min)

    record = ActivityLog(
        date=log_date,
        time=log_time,
        activity_type=item.activity_type,
        duration_min=item.duration_min,
        intensity=item.intensity,
        steps=steps,
        calories_burned=calories_burned,
        notes=item.notes,
    )
    db.add(record)

    # Sync with DailyMetric table
    daily = db.query(DailyMetric).filter(DailyMetric.date == log_date).first()
    if daily:
        daily.steps += steps
        daily.calories_burned += calories_burned
        daily.calories_active += calories_burned
        daily.active_minutes += item.duration_min
    else:
        daily = DailyMetric(
            date=log_date,
            steps=steps,
            steps_goal=10000,
            calories_burned=calories_burned + 400.0,
            calories_active=calories_burned,
            heart_rate_avg=72,
            heart_rate_resting=60,
            heart_rate_peak=115,
            active_minutes=item.duration_min,
        )
        db.add(daily)

    db.commit()
    db.refresh(record)
    return record


@app.get("/api/activity/logs", response_model=List[ActivityLogResponse], tags=["Activity"])
def get_activity_logs(date: Optional[str] = None, db: Session = Depends(get_db)):
    """Fetch workout logs."""
    query = db.query(ActivityLog)
    if date:
        query = query.filter(ActivityLog.date == date)
    return query.order_by(desc(ActivityLog.id)).all()


@app.delete("/api/activity/logs/{log_id}", tags=["Activity"])
def delete_activity_log(log_id: int, db: Session = Depends(get_db)):
    """Delete an activity log entry."""
    entry = db.query(ActivityLog).filter(ActivityLog.id == log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Activity log not found")

    daily = db.query(DailyMetric).filter(DailyMetric.date == entry.date).first()
    if daily:
        daily.steps = max(0, daily.steps - entry.steps)
        daily.calories_burned = max(0.0, daily.calories_burned - entry.calories_burned)
        daily.calories_active = max(0.0, daily.calories_active - entry.calories_burned)
        daily.active_minutes = max(0, daily.active_minutes - entry.duration_min)

    db.delete(entry)
    db.commit()
    return {"message": "Activity log deleted successfully", "id": log_id}


# ---------------------------------------------------------
# SLEEP TRACKER
# ---------------------------------------------------------

@app.post("/api/sleep/log", response_model=SleepLogResponse, tags=["Sleep"])
def log_sleep(item: SleepLogCreate, db: Session = Depends(get_db)):
    """Log sleep record."""
    log_date = item.date or datetime.date.today().strftime("%Y-%m-%d")
    total_hours = item.total_hours
    if not total_hours:
        total_hours = round(item.deep_sleep_hours + item.light_sleep_hours, 1)

    record = SleepLog(
        date=log_date,
        bedtime=item.bedtime,
        wake_time=item.wake_time,
        total_hours=total_hours,
        deep_sleep_hours=item.deep_sleep_hours,
        light_sleep_hours=item.light_sleep_hours,
        quality_rating=item.quality_rating,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/sleep/logs", response_model=List[SleepLogResponse], tags=["Sleep"])
def get_sleep_logs(date: Optional[str] = None, db: Session = Depends(get_db)):
    """Fetch sleep logs."""
    query = db.query(SleepLog)
    if date:
        query = query.filter(SleepLog.date == date)
    return query.order_by(desc(SleepLog.id)).all()


@app.delete("/api/sleep/logs/{log_id}", tags=["Sleep"])
def delete_sleep_log(log_id: int, db: Session = Depends(get_db)):
    """Delete a sleep log entry."""
    entry = db.query(SleepLog).filter(SleepLog.id == log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Sleep log not found")
    db.delete(entry)
    db.commit()
    return {"message": "Sleep log deleted successfully", "id": log_id}


# ---------------------------------------------------------
# CHALLENGE INTERACTIVE TOGGLE
# ---------------------------------------------------------

@app.post("/api/challenge/toggle", response_model=ChallengeToggleResponse, tags=["Dashboard"])
def toggle_challenge(item: ChallengeToggleRequest, db: Session = Depends(get_db)):
    """Toggle participation state for the Weekend Walk challenge."""
    today = datetime.date.today().strftime("%Y-%m-%d")
    daily = db.query(DailyMetric).filter(DailyMetric.date == today).first()
    if not daily:
        daily = DailyMetric(date=today, challenge_joined=True)
        db.add(daily)
        new_state = True
    else:
        daily.challenge_joined = not daily.challenge_joined
        new_state = daily.challenge_joined

    db.commit()
    msg = "Challenge Joined! Target: 25,000 steps" if new_state else "Left challenge. You can rejoin anytime!"
    return ChallengeToggleResponse(
        challenge_name=item.challenge_name,
        joined=new_state,
        message=msg,
    )


# ---------------------------------------------------------
# HERO DASHBOARD AGGREGATED STATS
# ---------------------------------------------------------

@app.get("/api/dashboard/stats", response_model=DashboardStatsResponse, tags=["Dashboard"])
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Returns rich aggregated stats powering the Bento Grid."""
    today_dt = datetime.date.today()
    today_str = today_dt.strftime("%Y-%m-%d")

    daily = db.query(DailyMetric).filter(DailyMetric.date == today_str).first()
    if not daily:
        daily = DailyMetric(
            date=today_str,
            steps=7540,
            steps_goal=10000,
            calories_burned=1200.0,
            calories_active=800.0,
            heart_rate_avg=72,
            heart_rate_resting=60,
            heart_rate_peak=110,
            active_minutes=45,
            challenge_joined=False,
        )
        db.add(daily)
        db.commit()
        db.refresh(daily)

    water_logs = db.query(WaterLog).filter(WaterLog.date == today_str).all()
    water_ml = sum(w.amount_ml for w in water_logs)
    water_glasses = round(water_ml / 250.0, 1)

    sleep_record = db.query(SleepLog).filter(SleepLog.date == today_str).order_by(desc(SleepLog.id)).first()
    if sleep_record:
        sleep_tot = sleep_record.total_hours
        sleep_deep = sleep_record.deep_sleep_hours
        sleep_light = sleep_record.light_sleep_hours
        sleep_qual = sleep_record.quality_rating
    else:
        sleep_tot, sleep_deep, sleep_light, sleep_qual = 7.5, 2.2, 5.3, 9

    food_logs = db.query(FoodLog).filter(FoodLog.date == today_str).all()
    protein_total = sum(f.protein for f in food_logs)
    carbs_total = sum(f.carbs for f in food_logs)
    fat_total = sum(f.fat for f in food_logs)
    cal_intake = sum(f.calories for f in food_logs)

    today_stats = TodayStats(
        date=today_str,
        steps=daily.steps,
        steps_goal=daily.steps_goal or 10000,
        steps_percentage=round((daily.steps / (daily.steps_goal or 10000)) * 100, 1),
        calories_burned=daily.calories_burned,
        calories_active=daily.calories_active,
        heart_rate_avg=daily.heart_rate_avg,
        heart_rate_resting=daily.heart_rate_resting,
        heart_rate_peak=daily.heart_rate_peak,
        water_glasses=water_glasses,
        water_goal_glasses=8,
        water_ml=water_ml,
        sleep_hours=sleep_tot,
        sleep_deep=sleep_deep,
        sleep_light=sleep_light,
        sleep_quality=sleep_qual,
        active_minutes=daily.active_minutes,
        challenge_joined=daily.challenge_joined,
    )

    weekly_act: List[WeeklyActivityPoint] = []
    for i in range(6, -1, -1):
        d = today_dt - datetime.timedelta(days=i)
        d_str = d.strftime("%Y-%m-%d")
        day_name = d.strftime("%a")
        m = db.query(DailyMetric).filter(DailyMetric.date == d_str).first()
        steps_val = m.steps if m else 7000
        act_val = m.active_minutes if m else 40
        cal_val = m.calories_burned if m else 1100.0
        weekly_act.append(
            WeeklyActivityPoint(
                day=day_name,
                date=d_str,
                steps=steps_val,
                active_minutes=act_val,
                calories_burned=cal_val,
            )
        )

    weekly_slp: List[WeeklySleepPoint] = []
    for i in range(6, -1, -1):
        d = today_dt - datetime.timedelta(days=i)
        d_str = d.strftime("%Y-%m-%d")
        day_name = d.strftime("%a")
        s = db.query(SleepLog).filter(SleepLog.date == d_str).order_by(desc(SleepLog.id)).first()
        if s:
            weekly_slp.append(
                WeeklySleepPoint(
                    day=day_name,
                    date=d_str,
                    deep_sleep_hours=s.deep_sleep_hours,
                    light_sleep_hours=s.light_sleep_hours,
                    total_hours=s.total_hours,
                    quality_rating=s.quality_rating,
                )
            )
        else:
            weekly_slp.append(
                WeeklySleepPoint(
                    day=day_name,
                    date=d_str,
                    deep_sleep_hours=2.0,
                    light_sleep_hours=5.2,
                    total_hours=7.2,
                    quality_rating=8,
                )
            )

    return DashboardStatsResponse(
        today=today_stats,
        weekly_activity=weekly_act,
        weekly_sleep=weekly_slp,
        macronutrients_today=MacroBreakdown(
            protein_g=round(protein_total, 1),
            carbs_g=round(carbs_total, 1),
            fat_g=round(fat_total, 1),
            total_calories=round(cal_intake, 1),
        ),
    )


# ---------------------------------------------------------
# UNIFIED HISTORY & CSV EXPORT SUPPORT
# ---------------------------------------------------------

@app.get("/api/history/all", response_model=List[HistoryItem], tags=["History"])
def get_all_history(
    category: Optional[str] = Query(None, description="All, Food, Activity, Water, Sleep"),
    db: Session = Depends(get_db),
):
    """Unified chronological health history."""
    items: List[HistoryItem] = []

    if not category or category.lower() in ["all", "food"]:
        for f in db.query(FoodLog).order_by(desc(FoodLog.date), desc(FoodLog.time)).all():
            items.append(
                HistoryItem(
                    id=f.id,
                    category="Food",
                    date=f.date,
                    time=f.time,
                    title=f"{f.food_name} ({f.meal_type})",
                    details=f"Serving: {f.serving_size} · P: {f.protein}g · C: {f.carbs}g · F: {f.fat}g",
                    metric=f"{f.calories} kcal",
                    extra={"source": f.source},
                )
            )

    if not category or category.lower() in ["all", "activity"]:
        for a in db.query(ActivityLog).order_by(desc(ActivityLog.date), desc(ActivityLog.time)).all():
            items.append(
                HistoryItem(
                    id=a.id,
                    category="Activity",
                    date=a.date,
                    time=a.time,
                    title=f"{a.activity_type} ({a.intensity})",
                    details=f"Duration: {a.duration_min} mins · Steps: {a.steps:,} {('· ' + a.notes) if a.notes else ''}",
                    metric=f"-{a.calories_burned} kcal",
                    extra={"intensity": a.intensity},
                )
            )

    if not category or category.lower() in ["all", "water"]:
        for w in db.query(WaterLog).order_by(desc(WaterLog.date), desc(WaterLog.time)).all():
            items.append(
                HistoryItem(
                    id=w.id,
                    category="Water",
                    date=w.date,
                    time=w.time,
                    title="Hydration Intake",
                    details=f"Consumed {w.amount_ml} ml ({w.glasses} glass{'es' if w.glasses != 1 else ''})",
                    metric=f"{w.amount_ml} ml",
                    extra={"glasses": w.glasses},
                )
            )

    if not category or category.lower() in ["all", "sleep"]:
        for s in db.query(SleepLog).order_by(desc(SleepLog.date)).all():
            items.append(
                HistoryItem(
                    id=s.id,
                    category="Sleep",
                    date=s.date,
                    time=s.wake_time,
                    title=f"Night Sleep ({s.quality_rating}/10 Quality)",
                    details=f"Bedtime: {s.bedtime} → Wake: {s.wake_time} · Deep: {s.deep_sleep_hours}h · Light: {s.light_sleep_hours}h",
                    metric=f"{s.total_hours} hrs",
                    extra={"quality": s.quality_rating},
                )
            )

    items.sort(key=lambda x: (x.date, x.time), reverse=True)
    return items


# ---------------------------------------------------------
# ANALYTICS & MULTI-WEEK TRENDS
# ---------------------------------------------------------

@app.get("/api/analytics/trends", tags=["Analytics"])
def get_analytics_trends(days: int = 14, db: Session = Depends(get_db)):
    """Multi-week trend data."""
    today_dt = datetime.date.today()
    dates_list = [(today_dt - datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days - 1, -1, -1)]

    calorie_intake = []
    calorie_burned = []
    hydration_ml = []
    sleep_hours = []

    for d_str in dates_list:
        f_logs = db.query(FoodLog).filter(FoodLog.date == d_str).all()
        day_intake = sum(f.calories for f in f_logs)
        calorie_intake.append(round(day_intake, 1))

        daily = db.query(DailyMetric).filter(DailyMetric.date == d_str).first()
        day_burn = daily.calories_burned if daily else 1150.0
        calorie_burned.append(round(day_burn, 1))

        w_logs = db.query(WaterLog).filter(WaterLog.date == d_str).all()
        day_water = sum(w.amount_ml for w in w_logs)
        hydration_ml.append(day_water if day_water > 0 else 1750)

        s_log = db.query(SleepLog).filter(SleepLog.date == d_str).order_by(desc(SleepLog.id)).first()
        day_sleep = s_log.total_hours if s_log else 7.4
        sleep_hours.append(day_sleep)

    all_foods = db.query(FoodLog).filter(FoodLog.date.in_(dates_list)).all()
    total_protein = sum(f.protein for f in all_foods)
    total_carbs = sum(f.carbs for f in all_foods)
    total_fat = sum(f.fat for f in all_foods)

    return {
        "dates": dates_list,
        "days_short": [datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%b %d") for d in dates_list],
        "calorie_intake": calorie_intake,
        "calorie_burned": calorie_burned,
        "hydration_ml": hydration_ml,
        "sleep_hours": sleep_hours,
        "macros": {
            "protein": round(total_protein, 1),
            "carbs": round(total_carbs, 1),
            "fat": round(total_fat, 1),
        },
    }


# ---------------------------------------------------------
# ADMIN & MANUAL DATA ENTRY STUDIO ENDPOINTS
# ---------------------------------------------------------

@app.post("/api/admin/override", response_model=TodayStats, tags=["Admin Studio"])
def override_kpi(override: AdminKpiOverride, db: Session = Depends(get_db)):
    """
    Directly updates or creates DailyMetric for any target date.
    Allows real-time judge showcase overrides for Steps, Calories, Heart Rate, Water, and Sleep.
    """
    target_date = override.date or datetime.date.today().strftime("%Y-%m-%d")

    daily = db.query(DailyMetric).filter(DailyMetric.date == target_date).first()
    if not daily:
        daily = DailyMetric(date=target_date)
        db.add(daily)

    if override.steps is not None:
        daily.steps = override.steps
    if override.steps_goal is not None:
        daily.steps_goal = override.steps_goal
    if override.calories_burned is not None:
        daily.calories_burned = override.calories_burned
    if override.calories_active is not None:
        daily.calories_active = override.calories_active
    if override.heart_rate_avg is not None:
        daily.heart_rate_avg = override.heart_rate_avg
    if override.heart_rate_resting is not None:
        daily.heart_rate_resting = override.heart_rate_resting
    if override.heart_rate_peak is not None:
        daily.heart_rate_peak = override.heart_rate_peak
    if override.active_minutes is not None:
        daily.active_minutes = override.active_minutes
    if override.challenge_joined is not None:
        daily.challenge_joined = override.challenge_joined

    # Synchronize Water Override if provided
    if override.water_glasses is not None or override.water_ml is not None:
        ml_val = override.water_ml if override.water_ml is not None else int(override.water_glasses * 250)
        # Clear today's water logs and insert one aggregate log
        db.query(WaterLog).filter(WaterLog.date == target_date).delete()
        db.add(WaterLog(
            date=target_date,
            time=datetime.datetime.now().strftime("%H:%M"),
            amount_ml=ml_val,
            glasses=round(ml_val / 250.0, 2),
        ))

    # Synchronize Sleep Override if provided
    if override.sleep_hours is not None:
        tot_slp = override.sleep_hours
        deep_slp = override.sleep_deep if override.sleep_deep is not None else round(tot_slp * 0.3, 1)
        light_slp = override.sleep_light if override.sleep_light is not None else round(tot_slp * 0.7, 1)
        qual_slp = override.sleep_quality if override.sleep_quality is not None else 8

        db.query(SleepLog).filter(SleepLog.date == target_date).delete()
        db.add(SleepLog(
            date=target_date,
            bedtime="23:00",
            wake_time="07:00",
            total_hours=tot_slp,
            deep_sleep_hours=deep_slp,
            light_sleep_hours=light_slp,
            quality_rating=qual_slp,
        ))

    db.commit()
    db.refresh(daily)

    # Compute updated today's stats to return
    water_logs = db.query(WaterLog).filter(WaterLog.date == target_date).all()
    water_ml = sum(w.amount_ml for w in water_logs)
    water_gl = round(water_ml / 250.0, 1)

    s_rec = db.query(SleepLog).filter(SleepLog.date == target_date).first()
    s_tot = s_rec.total_hours if s_rec else 7.5
    s_deep = s_rec.deep_sleep_hours if s_rec else 2.2
    s_light = s_rec.light_sleep_hours if s_rec else 5.3
    s_qual = s_rec.quality_rating if s_rec else 9

    return TodayStats(
        date=target_date,
        steps=daily.steps,
        steps_goal=daily.steps_goal or 10000,
        steps_percentage=round((daily.steps / (daily.steps_goal or 10000)) * 100, 1),
        calories_burned=daily.calories_burned,
        calories_active=daily.calories_active,
        heart_rate_avg=daily.heart_rate_avg,
        heart_rate_resting=daily.heart_rate_resting,
        heart_rate_peak=daily.heart_rate_peak,
        water_glasses=water_gl,
        water_goal_glasses=8,
        water_ml=water_ml,
        sleep_hours=s_tot,
        sleep_deep=s_deep,
        sleep_light=s_light,
        sleep_quality=s_qual,
        active_minutes=daily.active_minutes,
        challenge_joined=daily.challenge_joined,
    )


@app.post("/api/admin/reseed", tags=["Admin Studio"])
def reseed_demo(db: Session = Depends(get_db)):
    """Reset and re-seed 14 days of realistic showcase health records."""
    res = reseed_database()
    return res


@app.post("/api/admin/clear", tags=["Admin Studio"])
def clear_all(db: Session = Depends(get_db)):
    """Wipes all health records."""
    clear_all_tables(db)
    return {"status": "success", "message": "All records cleared from database."}


@app.post("/api/admin/simulate-sync", response_model=SimulateSyncResponse, tags=["Admin Studio"])
def simulate_live_spike(db: Session = Depends(get_db)):
    """
    Simulates a smart wearable auto-sync:
    Injects a dynamic activity spike (+1,500 - 2,500 steps, +140 - 240 kcal) into today's timeline.
    """
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    daily = db.query(DailyMetric).filter(DailyMetric.date == today_str).first()
    if not daily:
        daily = DailyMetric(date=today_str, steps=7540, calories_burned=1200.0, calories_active=800.0)
        db.add(daily)

    spiked_steps = random.randint(1450, 2600)
    spiked_calories = round(random.uniform(120.0, 240.0), 1)

    daily.steps += spiked_steps
    daily.calories_burned += spiked_calories
    daily.calories_active += spiked_calories
    daily.active_minutes += 25

    # Insert corresponding ActivityLog entry
    now_time = datetime.datetime.now().strftime("%H:%M")
    activity_entry = ActivityLog(
        date=today_str,
        time=now_time,
        activity_type="Running",
        duration_min=25,
        intensity="High",
        steps=spiked_steps,
        calories_burned=spiked_calories,
        notes="Wearable Auto-Sync · Live Dynamic Cadence Interval",
    )
    db.add(activity_entry)
    db.commit()

    return SimulateSyncResponse(
        status="success",
        message=f"Live wearable sync simulated! Added +{spiked_steps:,} steps & +{spiked_calories} kcal.",
        spiked_steps=spiked_steps,
        spiked_calories=spiked_calories,
        new_total_steps=daily.steps,
        new_total_calories=daily.calories_burned,
    )


@app.post("/api/admin/custom-food", response_model=CustomFoodResponse, tags=["Admin Studio"])
def add_custom_food(item: CustomFoodCreate, db: Session = Depends(get_db)):
    """Add a new food item into the local SQLite CustomFoodCatalog."""
    existing = db.query(CustomFoodCatalog).filter(CustomFoodCatalog.food_name == item.food_name).first()
    if existing:
        existing.serving_size = item.serving_size
        existing.calories = item.calories
        existing.protein = item.protein
        existing.carbs = item.carbs
        existing.fat = item.fat
        record = existing
    else:
        record = CustomFoodCatalog(
            food_name=item.food_name.strip(),
            serving_size=item.serving_size,
            calories=item.calories,
            protein=item.protein,
            carbs=item.carbs,
            fat=item.fat,
        )
        db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/admin/custom-foods", response_model=List[CustomFoodResponse], tags=["Admin Studio"])
def get_custom_foods(db: Session = Depends(get_db)):
    """List all custom foods."""
    return db.query(CustomFoodCatalog).order_by(desc(CustomFoodCatalog.id)).all()


@app.get("/api/admin/system-stats", response_model=SystemStatsResponse, tags=["Admin Studio"])
def get_system_stats(db: Session = Depends(get_db)):
    """Returns database table row counts and today's summary for live judge inspection."""
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    daily = db.query(DailyMetric).filter(DailyMetric.date == today_str).first()

    table_counts = {
        "daily_metrics": db.query(DailyMetric).count(),
        "water_logs": db.query(WaterLog).count(),
        "activity_logs": db.query(ActivityLog).count(),
        "food_logs": db.query(FoodLog).count(),
        "sleep_logs": db.query(SleepLog).count(),
        "custom_food_catalog": db.query(CustomFoodCatalog).count(),
    }

    today_summary = {
        "date": today_str,
        "steps": daily.steps if daily else 7540,
        "calories_burned": daily.calories_burned if daily else 1200.0,
        "heart_rate_avg": daily.heart_rate_avg if daily else 72,
        "active_minutes": daily.active_minutes if daily else 45,
    }

    return SystemStatsResponse(
        status="healthy",
        timestamp=datetime.datetime.utcnow().isoformat(),
        table_counts=table_counts,
        today_summary=today_summary,
    )
