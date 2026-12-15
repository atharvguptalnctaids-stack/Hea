# HealthTrack · Vitality & Performance OS

> **Apple Health Aesthetics Meets Modern Emerald Bento**  
> A college showcase project built with a two-tier Python architecture, fluid micro-animations, a custom SVG Vital-Pulse Emblem, and a live Admin & Manual Data Entry Studio.

---

## ⚡ Tech Stack & Architecture

- **Backend**: **FastAPI + Uvicorn** (`backend.py`)
  - REST API with MET energy expenditure calculations, Open Food Facts external API lookup, and offline fallback.
- **Frontend**: **Streamlit + Plotly Express / Graph Objects** (`app.py`)
  - Native bordered Bento cards, custom SVG Vital-Pulse Emblem, keyframe animations, locked static charts, and full mobile responsiveness.
- **Database**: **SQLite with SQLAlchemy ORM** (`database.py`)
  - Auto-seeding 14-day timeline ending today, with persistent tables: `DailyMetric`, `WaterLog`, `ActivityLog`, `FoodLog`, `SleepLog`, and `CustomFoodCatalog`.
- **Validation**: **Pydantic v2** (`schemas.py`)
  - Strict input/output contracts with cross-version backward compatibility.
- **Master Launcher**: **Python `run.py`**
  - Boots the FastAPI server on port `8000`, polls `/health`, and launches the Streamlit UI on port `8501`.

---

## 🚀 Quick Start Guide

### Option A: 1-Click Launchers (Recommended)

- **Windows**:
  Double-click **`run_windows.bat`**  
  *(Automatically creates `.venv`, installs requirements, and launches both services).*
- **macOS / Linux**:
  Open your terminal in the project folder and run:
  ```bash
  ./run_mac_linux.sh
  ```

---

### Option B: Manual Terminal Execution

1. **Create and activate a virtual environment**:
   ```bash
   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate

   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the platform**:
   ```bash
   python run.py
   ```
   *(Alternatively, running `streamlit run app.py` will also automatically detect and spawn the FastAPI backend daemon in the background).*

---

## 🌐 Live URLs & Access Points

| Service | Address | Description |
| :--- | :--- | :--- |
| **Web Dashboard (Laptop)** | `http://localhost:8501` | Main Apple Health-style Bento UI |
| **Web Dashboard (Mobile Wi-Fi)** | `http://<your_local_ip>:8501` | Responsive touch layout for phones/tablets |
| **Backend REST API** | `http://127.0.0.1:8000` | FastAPI service engine |
| **Interactive Swagger Docs** | `http://127.0.0.1:8000/docs` | Live API testbed & JSON schemas |
| **Backend Health Check** | `http://127.0.0.1:8000/health` | Liveness probe endpoint |

---

## 🔑 Showcase Features & Demo Controls

### 1. Auto-Seeded 14-Day Timeline
The moment you open the app, the database is automatically seeded with 14 days of realistic health data ending today:
- **Today's Baseline**: Exactly `7,540` steps, `1,200 kcal` burned (`800 kcal` active), `72 bpm` heart rate, `5/8` glasses of water (`1,250 ml`), and `7.5 hrs` sleep.
- All 7-day weekly activity area charts, sleep bars, history tables, and analytics trends appear lush and populated on second 1.

### 2. Admin & Manual Data Entry Studio
- **Access PIN**: `1234` *(or click the "1-Click Showcase Demo Unlock" button)*.
- **Tab A (Live KPI Override)**: Rewrite any date's Steps, Calories, Heart Rate, Water, or Sleep and click **"Push Live to Dashboard"** to watch the main dashboard update in real time.
- **Tab B (Custom Food & Backdated Entry)**: Add custom foods to the local SQLite catalog (instantly searchable in the food tracker) and log backdated workouts/meals.
- **Tab C (Judge Telemetry & Simulation Controls)**:
  - **Re-Seed 14 Days**: Reset the entire database to the pristine showcase state in one click.
  - **Inject Activity Spike**: Simulate a smart wearable sensor auto-sync (+1,800 steps, +185 kcal).
  - **Live Table Counts**: Inspect real-time SQLite row counts and raw JSON payloads for presentation examiners.

---

## 📂 Project Structure

```text
HealthTrack/
├── app.py              # Streamlit Apple Health Bento UI & animations
├── backend.py          # FastAPI REST backend & MET energy engine
├── database.py         # SQLAlchemy ORM models & 14-day auto-seeder
├── schemas.py          # Pydantic validation schemas
├── run.py              # Master single-command launcher
├── requirements.txt    # Project Python dependencies
├── run_windows.bat     # 1-click launcher for Windows
├── run_mac_linux.sh    # 1-click launcher for macOS/Linux (executable)
└── README.md           # Documentation & presentation guide
```

---

## 🛡️ External API & Offline Resilience
HealthTrack connects to the **Open Food Facts API** for live nutritional queries. If campus Wi-Fi blocks external requests or Open Food Facts times out, the backend instantly falls back to an embedded dictionary of **32+ verified popular foods** (Paneer, Oats, Chicken Breast, Banana, Rice, Dal, Eggs, Whey, etc.), guaranteeing zero crashes during live demonstrations.
