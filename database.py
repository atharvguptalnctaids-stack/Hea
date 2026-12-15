"""
HealthTrack - Database Layer & 14-Day Self-Seeder
SQLAlchemy ORM models, custom food catalog, and automated showcase data seeder.
"""

import os
import datetime
from typing import Generator
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    Boolean,
    DateTime,
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# Database path setup
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "healthtrack.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_FILE}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ---------------------------------------------------------
# DATABASE MODELS
# ---------------------------------------------------------

class DailyMetric(Base):
    """Aggregated daily statistics for dashboard overview and trends."""
    __tablename__ = "daily_metrics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, unique=True, index=True)  # YYYY-MM-DD
    steps = Column(Integer, default=0)
    steps_goal = Column(Integer, default=10000)
    calories_burned = Column(Float, default=0.0)
    calories_active = Column(Float, default=0.0)
    heart_rate_avg = Column(Integer, default=72)
    heart_rate_resting = Column(Integer, default=60)
    heart_rate_peak = Column(Integer, default=110)
    active_minutes = Column(Integer, default=0)
    challenge_joined = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class WaterLog(Base):
    """Hydration tracking log entries."""
    __tablename__ = "water_logs"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)  # YYYY-MM-DD
    time = Column(String)  # HH:MM
    amount_ml = Column(Integer)  # e.g., 250, 500
    glasses = Column(Float)  # 1 glass = 250 ml
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ActivityLog(Base):
    """Physical workout and exercise entries with MET-calculated calories."""
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)  # YYYY-MM-DD
    time = Column(String)  # HH:MM
    activity_type = Column(String)  # Running, Walking, Cycling, Gym Strength, Swimming, Yoga
    duration_min = Column(Integer)
    intensity = Column(String)  # Low, Moderate, High
    steps = Column(Integer, default=0)
    calories_burned = Column(Float, default=0.0)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class FoodLog(Base):
    """Nutritional log with macros and calories."""
    __tablename__ = "food_logs"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)  # YYYY-MM-DD
    time = Column(String)  # HH:MM
    meal_type = Column(String)  # Breakfast, Lunch, Dinner, Snack
    food_name = Column(String)
    serving_size = Column(String, default="100g")
    calories = Column(Float, default=0.0)
    protein = Column(Float, default=0.0)
    carbs = Column(Float, default=0.0)
    fat = Column(Float, default=0.0)
    source = Column(String, default="Verified DB")  # "Open Food Facts", "Verified DB", "Custom Admin"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class SleepLog(Base):
    """Sleep tracking entries with stage breakdown and quality rating."""
    __tablename__ = "sleep_logs"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)  # YYYY-MM-DD
    bedtime = Column(String)  # HH:MM (e.g. 23:15)
    wake_time = Column(String)  # HH:MM (e.g. 06:45)
    total_hours = Column(Float)  # e.g. 7.5
    deep_sleep_hours = Column(Float)  # e.g. 2.2
    light_sleep_hours = Column(Float)  # e.g. 5.3
    quality_rating = Column(Integer, default=8)  # 1-10 scale
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CustomFoodCatalog(Base):
    """Custom food catalog items added via the Admin Studio."""
    __tablename__ = "custom_food_catalog"

    id = Column(Integer, primary_key=True, index=True)
    food_name = Column(String, unique=True, index=True)
    serving_size = Column(String, default="100g")
    calories = Column(Float, default=0.0)
    protein = Column(Float, default=0.0)
    carbs = Column(Float, default=0.0)
    fat = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# ---------------------------------------------------------
# DEPENDENCY & SEEDING ENGINE
# ---------------------------------------------------------

def get_db() -> Generator[Session, None, None]:
    """FastAPI database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def clear_all_tables(db: Session) -> None:
    """Clear all records from all tables for clean resets."""
    db.query(DailyMetric).delete()
    db.query(WaterLog).delete()
    db.query(ActivityLog).delete()
    db.query(FoodLog).delete()
    db.query(SleepLog).delete()
    db.commit()


def seed_demo_data(db: Session) -> None:
    """
    Populates 14 days of realistic health data ending today.
    Guarantees today's dashboard displays the exact target showcase metrics:
    - Steps: 7,540
    - Calories burned: 1,200 kcal (Active: 800 kcal)
    - Heart rate: 72 bpm (Resting: 60, Peak: 110)
    - Water: 5/8 glasses (1,250 ml)
    - Sleep: 7.5 hrs (Deep: 2.2h, Light: 5.3h, Rating: 9)
    """
    today = datetime.date.today()

    # Pre-defined deterministic schedule for the 14 days (offset 13 down to 0)
    # Day offset 0 is TODAY.
    seeding_plan = [
        # offset, steps, cal_burn, cal_act, hr_avg, hr_rest, hr_peak, act_min, water_gl, sleep_tot, sleep_deep, sleep_light, sleep_score
        (13, 8420, 1150.0, 750.0, 71, 59, 115, 45, 7, 7.2, 2.0, 5.2, 8),
        (12, 9150, 1280.0, 840.0, 74, 62, 128, 55, 8, 7.8, 2.3, 5.5, 9),
        (11, 6800, 1020.0, 610.0, 69, 58, 108, 35, 6, 6.8, 1.8, 5.0, 7),
        (10, 10450, 1390.0, 920.0, 75, 61, 134, 60, 8, 8.0, 2.4, 5.6, 9),
        (9, 7920, 1180.0, 760.0, 72, 60, 112, 40, 7, 7.3, 2.1, 5.2, 8),
        (8, 11200, 1460.0, 980.0, 77, 63, 140, 65, 9, 8.2, 2.5, 5.7, 10),
        (7, 8640, 1220.0, 810.0, 73, 60, 118, 50, 7, 7.4, 2.1, 5.3, 8),
        (6, 9480, 1310.0, 860.0, 74, 61, 125, 55, 8, 7.6, 2.2, 5.4, 9),
        (5, 7100, 1080.0, 670.0, 70, 59, 110, 38, 6, 7.0, 1.9, 5.1, 7),
        (4, 10850, 1420.0, 940.0, 76, 62, 136, 60, 9, 7.9, 2.4, 5.5, 9),
        (3, 8250, 1190.0, 770.0, 71, 59, 114, 45, 7, 7.1, 2.0, 5.1, 8),
        (2, 9700, 1340.0, 880.0, 75, 61, 129, 55, 8, 7.7, 2.3, 5.4, 9),
        (1, 8900, 1260.0, 820.0, 73, 60, 120, 50, 8, 7.4, 2.1, 5.3, 8),
        # TODAY: Exact target metrics for the college showcase demo
        (0, 7540, 1200.0, 800.0, 72, 60, 110, 45, 5, 7.5, 2.2, 5.3, 9),
    ]

    food_templates = [
        # Template 1
        [
            ("Breakfast", "08:15", "Rolled Oats with Milk & Banana", "1 bowl (150g)", 420.0, 18.0, 68.0, 8.0),
            ("Lunch", "13:00", "Grilled Chicken Breast with Brown Rice & Dal", "1 plate (350g)", 580.0, 48.0, 55.0, 12.0),
            ("Snack", "17:15", "Greek Yogurt with Almonds", "1 bowl (120g)", 210.0, 16.0, 12.0, 9.0),
            ("Dinner", "20:30", "Whole Wheat Roti with Paneer & Mixed Veg", "2 rotis + curry", 480.0, 24.0, 52.0, 16.0),
        ],
        # Template 2
        [
            ("Breakfast", "08:30", "Egg Omelette (3 Eggs) with Whole Wheat Toast", "2 slices + eggs", 390.0, 26.0, 28.0, 18.0),
            ("Lunch", "13:30", "Paneer Tikka with Yellow Dal & Steamed Rice", "1 plate (320g)", 560.0, 28.0, 64.0, 18.0),
            ("Snack", "16:45", "Apple with Natural Peanut Butter", "1 apple + 1 tbsp", 190.0, 5.0, 26.0, 8.0),
            ("Dinner", "20:15", "Baked Salmon with Quinoa & Steamed Broccoli", "1 fillet + sides", 510.0, 38.0, 42.0, 15.0),
        ],
        # Template 3
        [
            ("Breakfast", "08:00", "Steamed Idli (3 pcs) with Sambar & Chutney", "3 idlis + sambar", 340.0, 12.0, 58.0, 5.0),
            ("Lunch", "13:15", "Rajma Chawal (Kidney Beans Curry with Rice)", "1 bowl (300g)", 520.0, 20.0, 78.0, 9.0),
            ("Snack", "17:30", "Whey Protein Shake with Chia Seeds", "1 scoop + milk", 230.0, 28.0, 10.0, 4.0),
            ("Dinner", "20:45", "Tofu Stir-Fry with Bell Peppers & Brown Rice", "1 bowl (280g)", 460.0, 24.0, 54.0, 11.0),
        ],
    ]

    activity_templates = [
        # Template 1
        [
            ("07:15", "Walking", 30, "Moderate", 3200, 140.0, "Morning brisk walk in the park"),
            ("18:30", "Running", 25, "Moderate", 2840, 280.0, "Sunset jog along community track"),
            ("12:45", "Walking", 15, "Low", 1500, 60.0, "Midday campus walk & stairs"),
        ],
        # Template 2
        [
            ("07:00", "Cycling", 40, "Moderate", 1200, 310.0, "Morning outdoor road cycle"),
            ("19:00", "Gym Strength", 45, "High", 3800, 340.0, "Upper body hypertrophy workout"),
            ("13:00", "Walking", 20, "Moderate", 2100, 90.0, "Post-lunch walk"),
        ],
        # Template 3
        [
            ("07:30", "Swimming", 35, "Moderate", 1500, 290.0, "Freestyle laps"),
            ("18:00", "Yoga", 40, "Low", 800, 130.0, "Evening mobility and relaxation vinyasa"),
            ("11:30", "Walking", 30, "Moderate", 3400, 140.0, "Campus commute walking"),
        ],
    ]

    for offset, steps, cal_burn, cal_act, hr_avg, hr_rest, hr_peak, act_min, water_gl, sl_tot, sl_deep, sl_light, sl_score in seeding_plan:
        log_date = (today - datetime.timedelta(days=offset)).strftime("%Y-%m-%d")

        # 1. Daily Metric
        daily = DailyMetric(
            date=log_date,
            steps=steps,
            steps_goal=10000,
            calories_burned=cal_burn,
            calories_active=cal_act,
            heart_rate_avg=hr_avg,
            heart_rate_resting=hr_rest,
            heart_rate_peak=hr_peak,
            active_minutes=act_min,
            challenge_joined=(offset % 3 == 0 and offset != 0),  # Today starts False
        )
        db.add(daily)

        # 2. Water Logs
        times = ["08:30", "11:00", "13:30", "16:00", "18:30", "20:00", "21:30", "22:15"]
        for i in range(water_gl):
            w_time = times[i % len(times)]
            db.add(WaterLog(
                date=log_date,
                time=w_time,
                amount_ml=250,
                glasses=1.0,
            ))

        # 3. Sleep Log
        db.add(SleepLog(
            date=log_date,
            bedtime="23:15",
            wake_time="06:45",
            total_hours=sl_tot,
            deep_sleep_hours=sl_deep,
            light_sleep_hours=sl_light,
            quality_rating=sl_score,
        ))

        # 4. Food Logs
        food_choice = food_templates[offset % len(food_templates)]
        selected_meals = food_choice[:-1] if offset == 0 else food_choice
        for meal_type, f_time, f_name, serving, cals, p, c, f in selected_meals:
            db.add(FoodLog(
                date=log_date,
                time=f_time,
                meal_type=meal_type,
                food_name=f_name,
                serving_size=serving,
                calories=cals,
                protein=p,
                carbs=c,
                fat=f,
                source="Verified DB",
            ))

        # 5. Activity Logs
        act_choice = activity_templates[offset % len(activity_templates)]
        for a_time, a_type, dur, intensity, stp, burn, note in act_choice:
            db.add(ActivityLog(
                date=log_date,
                time=a_time,
                activity_type=a_type,
                duration_min=dur,
                intensity=intensity,
                steps=stp,
                calories_burned=burn,
                notes=note,
            ))

    # Seed Custom Food Catalog if empty
    if db.query(CustomFoodCatalog).count() == 0:
        db.add(CustomFoodCatalog(
            food_name="Protein Smoothie Bowl",
            serving_size="1 bowl (250g)",
            calories=320.0,
            protein=25.0,
            carbs=42.0,
            fat=6.0,
        ))
        db.add(CustomFoodCatalog(
            food_name="Almond Flour Keto Pancake",
            serving_size="2 pancakes (120g)",
            calories=280.0,
            protein=14.0,
            carbs=8.0,
            fat=22.0,
        ))

    db.commit()


def reseed_database() -> dict:
    """Wipes and reseeds the entire 14-day timeline cleanly."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        clear_all_tables(db)
        seed_demo_data(db)
        counts = {
            "daily_metrics": db.query(DailyMetric).count(),
            "water_logs": db.query(WaterLog).count(),
            "activity_logs": db.query(ActivityLog).count(),
            "food_logs": db.query(FoodLog).count(),
            "sleep_logs": db.query(SleepLog).count(),
        }
        return {"status": "success", "message": "Database reseeded to pristine 14-day showcase state.", "counts": counts}
    finally:
        db.close()


def init_db() -> None:
    """Create all tables and seed 14-day demo data if database is empty."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        count = db.query(DailyMetric).count()
        if count == 0:
            seed_demo_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("HealthTrack database initialized and verified.")
