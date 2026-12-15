"""
HealthTrack - Apple Health Meets Emerald Bento UI
Senior UI/Motion Design Edition with clean HTML rendering (zero raw code blocks),
unified bordered Bento containers, locked un-clippable Plotly charts, and full mobile responsiveness.
"""

import datetime
import re
import time
from typing import Optional, Dict, Any, List
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

# Configure Streamlit Page
st.set_page_config(
    page_title="HealthTrack · Vitality & Performance OS",
    page_icon="💚",
    layout="wide",
    initial_sidebar_state="expanded",
)

BACKEND_URL = "http://127.0.0.1:8000"


# ---------------------------------------------------------
# AUTO-START BACKEND DAEMON IF LAUNCHED VIA `streamlit run`
# ---------------------------------------------------------

def ensure_backend_running() -> None:
    """
    Checks if FastAPI backend is listening on http://127.0.0.1:8000/health.
    If not, automatically spawns uvicorn in a background daemon thread so
    running `streamlit run app.py` directly works with zero manual setup.
    """
    import urllib.request
    try:
        req = urllib.request.Request(f"{BACKEND_URL}/health", headers={"User-Agent": "HealthTrack-Check/1.0"})
        with urllib.request.urlopen(req, timeout=0.8) as resp:
            if resp.status == 200:
                return
    except Exception:
        pass

    import threading
    import asyncio
    def start_uvicorn():
        import uvicorn
        import backend
        config = uvicorn.Config(backend.app, host="127.0.0.1", port=8000, log_level="warning")
        server = uvicorn.Server(config)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(server.serve())

    if "backend_daemon_started" not in st.session_state:
        st.session_state["backend_daemon_started"] = True
        t = threading.Thread(target=start_uvicorn, daemon=True)
        t.start()
        time.sleep(1.2)


ensure_backend_running()


# ---------------------------------------------------------
# FAIL-SAFE HTML RENDERER (ELIMINATES RAW CODE BLOCKS)
# ---------------------------------------------------------

def render_html(html_str: str) -> None:
    """
    Cleans leading whitespace, indentation, and trailing lines so Streamlit's
    markdown parser never misinterprets 4-space indented HTML as raw code blocks.
    """
    clean_html = re.sub(r'\n\s+', ' ', html_str).strip()
    st.markdown(clean_html, unsafe_allow_html=True)


# ---------------------------------------------------------
# BESPOKE SVG EMBLEMS (INLINE STRIPPED - NO APPLE LOGO)
# ---------------------------------------------------------

HEALTH_EMBLEM_SVG = (
    '<svg width="40" height="40" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" '
    'style="filter: drop-shadow(0 4px 10px rgba(16, 185, 129, 0.35)); flex-shrink: 0;">'
    '<defs>'
    '<linearGradient id="emblemGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#10B981"/><stop offset="50%" stop-color="#059669"/><stop offset="100%" stop-color="#047857"/>'
    '</linearGradient>'
    '<linearGradient id="leafGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#A7F3D0"/><stop offset="100%" stop-color="#34D399"/>'
    '</linearGradient>'
    '</defs>'
    '<rect width="100" height="100" rx="28" fill="url(#emblemGrad)"/>'
    '<path d="M 58 38 C 66 22, 84 24, 84 38 C 84 52, 70 50, 58 38 Z" fill="url(#leafGrad)" opacity="0.95"/>'
    '<circle cx="72" cy="33" r="3.5" fill="#FFFFFF" opacity="0.8"/>'
    '<path d="M 16 54 L 32 54 L 40 32 L 50 72 L 60 40 L 68 54 L 84 54" stroke="#FFFFFF" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

BEATING_HEART_SVG = (
    '<svg class="heartbeat-icon" width="20" height="20" viewBox="0 0 24 24" fill="#EF4444" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>'
    '</svg>'
)


# ---------------------------------------------------------
# UNBREAKABLE PLOTLY CONFIG (NO ZOOM, PAN, OR CLIPPING)
# ---------------------------------------------------------

PLOT_CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "showAxisDragHandles": False,
    "staticPlot": True,  # Behaves like crisp native Apple Health widgets on mobile & desktop
}


# ---------------------------------------------------------
# ADVANCED RESPONSIVE CSS & BENTO CONTAINER OVERRIDES
# ---------------------------------------------------------

APPLE_STYLE_CSS = """
<style>
/* Modern typography stack */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Main Canvas Styling */
.stApp {
    background-color: #F5F7F6 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Plus Jakarta Sans", "Inter", sans-serif !important;
    color: #0F172A;
}

/* Hide Streamlit menu/footer, but KEEP the header so the sidebar toggle works. */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: visible !important;}
[data-testid="stHeader"] {
    visibility: visible !important;
    background: transparent !important;
}
[data-testid="stSidebarCollapsedControl"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
}
[data-testid="stSidebarCollapsedControl"] button {
    visibility: visible !important;
    opacity: 1 !important;
}
.block-container {
    padding-top: 1.25rem !important;
    padding-bottom: 2.5rem !important;
    padding-left: 1.8rem !important;
    padding-right: 1.8rem !important;
    max-width: 1400px;
}

/* ---------------------------------------------------------
   NATIVE BORDERED CONTAINER OVERRIDE (UNIFIED BENTO CARDS)
--------------------------------------------------------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border-radius: 22px !important;
    border: 1px solid #E6ECEA !important;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.04) !important;
    padding: 20px 22px !important;
    transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s ease, border-color 0.2s ease !important;
    margin-bottom: 16px !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(16, 185, 129, 0.10) !important;
    border-color: #A7F3D0 !important;
}

/* ---------------------------------------------------------
   KEYFRAME ANIMATIONS
--------------------------------------------------------- */
@keyframes heartbeat {
    0% { transform: scale(1); }
    14% { transform: scale(1.22); }
    28% { transform: scale(1); }
    42% { transform: scale(1.16); }
    70% { transform: scale(1); }
}

@keyframes pulseGlow {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
    70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

.heartbeat-icon {
    display: inline-block;
    animation: heartbeat 0.83s ease-in-out infinite;
    transform-origin: center;
}

.pulse-indicator {
    display: inline-block;
    width: 8px;
    height: 8px;
    background-color: #10B981;
    border-radius: 50%;
    animation: pulseGlow 2s infinite;
}

/* ---------------------------------------------------------
   PILL BADGES & METRIC TYPOGRAPHY
--------------------------------------------------------- */
.badge-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: -0.01em;
}
.badge-emerald { background: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; }
.badge-mint    { background: #F0FDF4; color: #15803D; border: 1px solid #BBF7D0; }
.badge-rose    { background: #FFF1F2; color: #BE123C; border: 1px solid #FECDD3; }
.badge-indigo  { background: #EEF2FF; color: #4338CA; border: 1px solid #C7D2FE; }
.badge-cyan    { background: #F0F9FF; color: #0369A1; border: 1px solid #BAE6FD; }
.badge-dark    { background: #0F172A; color: #F8FAFC; }

.metric-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}
.metric-label {
    font-size: 0.82rem;
    font-weight: 700;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.metric-value {
    font-size: clamp(1.85rem, 3.5vw, 2.45rem);
    font-weight: 800;
    color: #0F172A;
    line-height: 1.1;
    letter-spacing: -0.03em;
    margin-bottom: 6px;
}
.metric-value-emerald {
    color: #10B981;
}
.metric-subtext {
    font-size: 0.84rem;
    color: #64748B;
    font-weight: 600;
}

/* Animated Progress Bars */
.progress-bar-container {
    width: 100%;
    height: 8px;
    background-color: #F1F5F9;
    border-radius: 9999px;
    overflow: hidden;
    margin: 10px 0 8px 0;
}
.progress-bar-fill-emerald {
    height: 100%;
    background: linear-gradient(90deg, #10B981, #059669);
    border-radius: 9999px;
    transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1);
}
.progress-bar-fill-cyan {
    height: 100%;
    background: linear-gradient(90deg, #38BDF8, #0EA5E9);
    border-radius: 9999px;
    transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1);
}
.progress-bar-fill-rose {
    height: 100%;
    background: linear-gradient(90deg, #F43F5E, #E11D48);
    border-radius: 9999px;
    transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1);
}

/* Sidebar Customization */
[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E6ECEA !important;
}

/* Primary Action Buttons */
div.stButton > button:first-child {
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-radius: 12px !important;
    border: none !important;
    padding: 0.55rem 1.25rem !important;
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.25) !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
div.stButton > button:first-child:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 22px rgba(16, 185, 129, 0.38) !important;
}

/* History Rows */
.history-row {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 16px 20px;
    border: 1px solid #E6ECEA;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: all 0.18s ease;
}
.history-row:hover {
    border-color: #CBD5E1;
    box-shadow: 0 4px 12px rgba(0,0,0,0.03);
}

/* ---------------------------------------------------------
   RESPONSIVE DESIGN (PHONES, TABLETS, LAPTOPS)
--------------------------------------------------------- */
@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 1rem !important;
    }
    /* Auto stack columns vertically on small touchscreens */
    [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
        margin-bottom: 10px !important;
    }
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        padding: 16px 16px !important;
        border-radius: 18px !important;
    }
    div.stButton > button:first-child {
        min-height: 44px !important;
        width: 100% !important;
    }
}
</style>
"""

render_html(APPLE_STYLE_CSS)


# ---------------------------------------------------------
# BACKEND API CLIENT WITH DUAL-MODE RESILIENCE
# ---------------------------------------------------------

import database
from database import SessionLocal, DailyMetric, WaterLog, ActivityLog, FoodLog, SleepLog, CustomFoodCatalog
import backend
from schemas import (
    ActivityLogCreate,
    FoodLogCreate,
    WaterLogCreate,
    SleepLogCreate,
    ChallengeToggleRequest,
    AdminKpiOverride,
    CustomFoodCreate,
)


def to_dict(obj: Any) -> Any:
    """Helper to convert Pydantic models to dict across v1 and v2."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "dict"):
        return obj.dict()
    return obj


def api_get(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Any]:
    """Execute GET request with in-process fallback."""
    try:
        resp = requests.get(f"{BACKEND_URL}{endpoint}", params=params, timeout=1.5)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass

    db = SessionLocal()
    try:
        if endpoint == "/health":
            return {"status": "healthy", "service": "HealthTrack API (Embedded)", "version": "1.0.0"}
        elif endpoint == "/api/dashboard/stats":
            return to_dict(backend.get_dashboard_stats(db))
        elif endpoint == "/api/food/search":
            q = (params or {}).get("query", "")
            return to_dict(backend.search_food(q, db=db))
        elif endpoint == "/api/food/logs":
            d = (params or {}).get("date")
            return [to_dict(x) for x in backend.get_food_logs(date=d, db=db)]
        elif endpoint == "/api/water/logs":
            d = (params or {}).get("date")
            return [to_dict(x) for x in backend.get_water_logs(date=d, db=db)]
        elif endpoint == "/api/activity/logs":
            d = (params or {}).get("date")
            return [to_dict(x) for x in backend.get_activity_logs(date=d, db=db)]
        elif endpoint == "/api/sleep/logs":
            d = (params or {}).get("date")
            return [to_dict(x) for x in backend.get_sleep_logs(date=d, db=db)]
        elif endpoint == "/api/history/all":
            cat = (params or {}).get("category")
            return [to_dict(x) for x in backend.get_all_history(category=cat, db=db)]
        elif endpoint == "/api/analytics/trends":
            days = int((params or {}).get("days", 14))
            return backend.get_analytics_trends(days=days, db=db)
        elif endpoint == "/api/admin/system-stats":
            return to_dict(backend.get_system_stats(db=db))
        elif endpoint == "/api/admin/custom-foods":
            return [to_dict(x) for x in backend.get_custom_foods(db=db)]
    finally:
        db.close()
    return None


def api_post(endpoint: str, json_data: Dict[str, Any]) -> Optional[Any]:
    """Execute POST request with in-process fallback."""
    try:
        resp = requests.post(f"{BACKEND_URL}{endpoint}", json=json_data, timeout=2.0)
        if resp.status_code in [200, 201]:
            return resp.json()
    except Exception:
        pass

    db = SessionLocal()
    try:
        if endpoint == "/api/water/log":
            return to_dict(backend.log_water(WaterLogCreate(**json_data), db=db))
        elif endpoint == "/api/activity/log":
            return to_dict(backend.log_activity(ActivityLogCreate(**json_data), db=db))
        elif endpoint == "/api/food/log":
            return to_dict(backend.log_food(FoodLogCreate(**json_data), db=db))
        elif endpoint == "/api/sleep/log":
            return to_dict(backend.log_sleep(SleepLogCreate(**json_data), db=db))
        elif endpoint == "/api/challenge/toggle":
            return to_dict(backend.toggle_challenge(ChallengeToggleRequest(**json_data), db=db))
        elif endpoint == "/api/admin/override":
            return to_dict(backend.override_kpi(AdminKpiOverride(**json_data), db=db))
        elif endpoint == "/api/admin/reseed":
            return backend.reseed_demo(db=db)
        elif endpoint == "/api/admin/clear":
            return backend.clear_all(db=db)
        elif endpoint == "/api/admin/simulate-sync":
            return to_dict(backend.simulate_live_spike(db=db))
        elif endpoint == "/api/admin/custom-food":
            return to_dict(backend.add_custom_food(CustomFoodCreate(**json_data), db=db))
    finally:
        db.close()
    return None


def api_delete(endpoint: str) -> bool:
    """Execute DELETE request with in-process fallback."""
    try:
        resp = requests.delete(f"{BACKEND_URL}{endpoint}", timeout=1.5)
        if resp.status_code == 200:
            return True
    except Exception:
        pass

    db = SessionLocal()
    try:
        parts = endpoint.strip("/").split("/")
        if len(parts) >= 4 and parts[0] == "api" and parts[2] == "logs":
            category = parts[1]
            log_id = int(parts[3])
            if category == "food":
                backend.delete_food_log(log_id, db=db)
                return True
            elif category == "water":
                backend.delete_water_log(log_id, db=db)
                return True
            elif category == "activity":
                backend.delete_activity_log(log_id, db=db)
                return True
            elif category == "sleep":
                backend.delete_sleep_log(log_id, db=db)
                return True
    except Exception:
        return False
    finally:
        db.close()
    return False


# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------

with st.sidebar:
    render_html(
        f'<div style="display: flex; align-items: center; gap: 12px; margin-bottom: 22px;">'
        f'{HEALTH_EMBLEM_SVG}'
        f'<div>'
        f'<h2 style="margin: 0; font-size: 1.3rem; font-weight: 800; color: #0F172A; letter-spacing: -0.03em;">HealthTrack</h2>'
        f'<div style="display: flex; align-items: center; gap: 6px; margin-top: 2px;">'
        f'<span class="pulse-indicator"></span>'
        f'<span style="font-size: 0.72rem; font-weight: 700; color: #059669; text-transform: uppercase; letter-spacing: 0.04em;">API Connected</span>'
        f'</div></div></div>'
    )

    module = st.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "💧 Water Tracker",
            "🏃 Activity Tracker",
            "🥗 Food Tracker",
            "🌙 Sleep Tracker",
            "📜 History",
            "📈 Analytics",
            "⚙️ Admin & Manual Studio",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    render_html(
        '<div style="background: #F8FAFC; border-radius: 12px; padding: 12px; border: 1px solid #E2E8F0;">'
        '<div style="font-size: 0.72rem; font-weight: 700; color: #64748B; text-transform: uppercase;">System Architecture</div>'
        '<div style="font-size: 0.82rem; font-weight: 600; color: #0F172A; margin-top: 4px;">FastAPI 1.0 + SQLite ORM</div>'
        '<div style="font-size: 0.75rem; color: #10B981; font-weight: 600; margin-top: 2px;">Bespoke Vital-Pulse Engine</div>'
        '</div>'
    )
    st.caption("College Showcase Edition · 2026")


# =========================================================
# MODULE 1: BENTO DASHBOARD (HERO + SECOND ROW)
# =========================================================

if module == "📊 Dashboard":
    hdr_left, hdr_right = st.columns([2.2, 1.0])
    with hdr_left:
        render_html(
            f'<div style="margin-bottom: 18px;">'
            f'<div style="display: flex; align-items: center; gap: 10px;">'
            f'<h1 style="font-size: 2.1rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.03em;">Vitality Overview</h1>'
            f'<span class="badge-pill badge-emerald">Live Monitored</span>'
            f'</div>'
            f'<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Today, {datetime.date.today().strftime("%A, %B %d")}</p>'
            f'</div>'
        )
    with hdr_right:
        render_html("<div style='height: 8px;'></div>")
        if st.button("🔄 Sync Live Data", key="sync_dash_btn", use_container_width=True):
            st.toast("Syncing live telemetry with FastAPI...", icon="⚡")
            time.sleep(0.3)
            st.rerun()

    stats = api_get("/api/dashboard/stats")
    if not stats:
        st.error("Connecting to telemetry service...")
        st.stop()

    t = stats["today"]

    # -----------------------------------------------------
    # TOP ROW: 3 HERO BENTO CARDS (INSIDE NATIVE CONTAINERS)
    # -----------------------------------------------------
    col1, col2, col3 = st.columns(3)

    # CARD 1: DAILY STEPS
    with col1:
        with st.container(border=True):
            render_html(
                f'<div class="metric-header">'
                f'<span class="metric-label">Daily Steps</span>'
                f'<span class="badge-pill badge-emerald">🏃 Motion</span>'
                f'</div>'
                f'<div class="metric-value">{t["steps"]:,}</div>'
                f'<div class="progress-bar-container">'
                f'<div class="progress-bar-fill-emerald" style="width: {min(100.0, t["steps_percentage"])}%;"></div>'
                f'</div>'
                f'<div class="metric-subtext" style="display: flex; justify-content: space-between; margin-top: 6px;">'
                f'<span>Goal: {t["steps_goal"]:,}</span>'
                f'<span style="color: #10B981; font-weight: 700;">+2% today</span>'
                f'</div>'
            )

    # CARD 2: CALORIES BURNED (WITH INLINE SMOOTH SPARKLINE)
    with col2:
        with st.container(border=True):
            render_html(
                f'<div class="metric-header">'
                f'<span class="metric-label">Calories Burned</span>'
                f'<span class="badge-pill badge-mint">🔥 Energy</span>'
                f'</div>'
                f'<div class="metric-value metric-value-emerald">{int(t["calories_burned"]):,} '
                f'<span style="font-size: 1.2rem; font-weight: 600; color: #64748B;">kcal</span></div>'
            )

            # Locked sparkline inside the card
            cals_curve = [180, 320, 560, 720, 910, 1050, int(t["calories_burned"])]
            fig_spark = go.Figure()
            fig_spark.add_trace(
                go.Scatter(
                    x=[8, 10, 12, 14, 16, 18, 20],
                    y=cals_curve,
                    mode="lines",
                    line=dict(color="#10B981", width=3, shape="spline"),
                    fill="tozeroy",
                    fillcolor="rgba(16, 185, 129, 0.14)",
                    hoverinfo="none",
                )
            )
            fig_spark.update_layout(
                height=42,
                margin=dict(l=0, r=0, t=2, b=2),
                xaxis=dict(visible=False, fixedrange=True),
                yaxis=dict(visible=False, fixedrange=True, range=[0, max(cals_curve) * 1.25]),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                dragmode=False,
            )
            st.plotly_chart(fig_spark, use_container_width=True, config=PLOT_CONFIG)

            render_html(
                f'<div style="font-size: 0.84rem; color: #64748B; font-weight: 600; margin-top: 4px;">'
                f'Active: <b style="color: #0F172A;">{int(t["calories_active"])} kcal</b> · Basal: 400 kcal'
                f'</div>'
            )

    # CARD 3: HEART RATE (WITH BEATING HEART ANIMATION)
    with col3:
        with st.container(border=True):
            render_html(
                f'<div class="metric-header">'
                f'<span class="metric-label">Heart Rate</span>'
                f'<span class="badge-pill badge-rose" style="display: inline-flex; align-items: center; gap: 6px;">'
                f'{BEATING_HEART_SVG}'
                f'<span>Pulse</span>'
                f'</span>'
                f'</div>'
                f'<div class="metric-value">{t["heart_rate_avg"]} '
                f'<span style="font-size: 1.2rem; font-weight: 600; color: #64748B;">bpm</span></div>'
                f'<div class="progress-bar-container">'
                f'<div class="progress-bar-fill-rose" style="width: 65%;"></div>'
                f'</div>'
                f'<div class="metric-subtext" style="display: flex; justify-content: space-between; margin-top: 6px;">'
                f'<span>Resting: <b style="color: #0F172A;">{t["heart_rate_resting"]} bpm</b></span>'
                f'<span>Peak: <b style="color: #0F172A;">{t["heart_rate_peak"]} bpm</b></span>'
                f'</div>'
            )

    # -----------------------------------------------------
    # SECOND ROW: BENTO GRID (ALL 7 DAYS VISIBLE, NO CLIPPING)
    # -----------------------------------------------------
    row2_left, row2_right = st.columns([1.35, 1.0])

    # LEFT: ACTIVITY OVERVIEW (WEEKLY) DUAL SPLINE AREA
    with row2_left:
        with st.container(border=True):
            render_html(
                '<div class="metric-header" style="margin-bottom: 4px;">'
                '<div>'
                '<span class="metric-label">Activity Overview (Weekly)</span>'
                '<h3 style="margin: 2px 0 0 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">Steps vs Active Minutes</h3>'
                '</div>'
                '<span class="badge-pill badge-emerald">Mon – Sun</span>'
                '</div>'
            )

            act_df = pd.DataFrame(stats["weekly_activity"])
            steps_list = act_df["steps"].tolist()
            active_mins_list = act_df["active_minutes"].tolist()
            max_steps = max(steps_list) if steps_list else 10000
            max_mins = max(active_mins_list) if active_mins_list else 60

            fig_act = go.Figure()
            fig_act.add_trace(
                go.Scatter(
                    x=act_df["day"],
                    y=act_df["steps"],
                    name="Steps",
                    mode="lines",
                    line=dict(color="#10B981", width=3.5, shape="spline"),
                    fill="tozeroy",
                    fillcolor="rgba(16, 185, 129, 0.16)",
                    yaxis="y",
                )
            )
            fig_act.add_trace(
                go.Scatter(
                    x=act_df["day"],
                    y=act_df["active_minutes"],
                    name="Active Mins",
                    mode="lines+markers",
                    line=dict(color="#059669", width=2.5, dash="dot", shape="spline"),
                    marker=dict(size=7, color="#047857"),
                    yaxis="y2",
                )
            )

            # Locked layout with generous Y-axis headroom so spline curves never clip
            fig_act.update_layout(
                height=295,
                margin=dict(l=8, r=8, t=10, b=10),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                dragmode=False,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
                xaxis=dict(
                    showgrid=False,
                    linecolor="#E6ECEA",
                    fixedrange=True,
                    categoryorder="array",
                    categoryarray=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                    tickfont=dict(family="Inter, sans-serif", size=12, color="#64748B"),
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#F1F5F9",
                    fixedrange=True,
                    range=[0, max_steps * 1.25],  # 25% top padding to prevent curve clipping
                    tickfont=dict(family="Inter, sans-serif", size=11, color="#64748B"),
                ),
                yaxis2=dict(
                    title="",
                    overlaying="y",
                    side="right",
                    showgrid=False,
                    fixedrange=True,
                    range=[0, max_mins * 1.30],   # 30% top padding for secondary axis
                    tickfont=dict(family="Inter, sans-serif", size=11, color="#059669"),
                ),
            )
            st.plotly_chart(fig_act, use_container_width=True, config=PLOT_CONFIG)

    # RIGHT: SLEEP QUALITY (TOP) + SPLIT MINI CARDS (BOTTOM)
    with row2_right:
        # RIGHT TOP: SLEEP QUALITY GROUPED BARS
        with st.container(border=True):
            render_html(
                f'<div class="metric-header" style="margin-bottom: 2px;">'
                f'<div>'
                f'<span class="metric-label">Sleep Quality</span>'
                f'<h4 style="margin: 2px 0 0 0; font-size: 1.05rem; font-weight: 800; color: #0F172A;">Last 7 Nights</h4>'
                f'</div>'
                f'<span class="badge-pill badge-dark">🌙 {t["sleep_hours"]} hrs Last night</span>'
                f'</div>'
            )

            slp_df = pd.DataFrame(stats["weekly_sleep"])
            fig_slp = go.Figure()
            fig_slp.add_trace(
                go.Bar(
                    x=slp_df["day"],
                    y=slp_df["deep_sleep_hours"],
                    name="Deep Sleep",
                    marker_color="#6366F1",
                    marker_line_width=0,
                )
            )
            fig_slp.add_trace(
                go.Bar(
                    x=slp_df["day"],
                    y=slp_df["light_sleep_hours"],
                    name="Light Sleep",
                    marker_color="#C7D2FE",
                    marker_line_width=0,
                )
            )
            fig_slp.update_layout(
                barmode="stack",
                height=135,
                margin=dict(l=8, r=8, t=5, b=5),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                dragmode=False,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10)),
                xaxis=dict(
                    showgrid=False,
                    linecolor="#E6ECEA",
                    fixedrange=True,
                    categoryorder="array",
                    categoryarray=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                    tickfont=dict(size=10, color="#64748B"),
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#F1F5F9",
                    fixedrange=True,
                    range=[0, 10.5],
                    tickfont=dict(size=10, color="#64748B"),
                ),
            )
            st.plotly_chart(fig_slp, use_container_width=True, config=PLOT_CONFIG)

        # RIGHT BOTTOM: 2 SPLIT MINI CARDS
        mini_c1, mini_c2 = st.columns(2)

        # MINI CARD A: HYDRATION GOAL
        with mini_c1:
            with st.container(border=True):
                render_html(
                    f'<div style="display: flex; justify-content: space-between; align-items: center;">'
                    f'<span class="metric-label" style="font-size: 0.75rem;">Hydration</span>'
                    f'<span class="badge-pill badge-cyan" style="font-size: 0.7rem; padding: 2px 6px;">💧 Water</span>'
                    f'</div>'
                    f'<div style="font-size: 1.45rem; font-weight: 800; color: #0284C7; margin: 4px 0;">'
                    f'{t["water_glasses"]:.0f} / {t["water_goal_glasses"]} '
                    f'<span style="font-size: 0.85rem; color: #64748B; font-weight: 600;">Glasses</span>'
                    f'</div>'
                    f'<div class="progress-bar-container" style="height: 6px; margin: 6px 0 10px 0;">'
                    f'<div class="progress-bar-fill-cyan" style="width: {min(100.0, (t["water_glasses"]/t["water_goal_glasses"])*100)}%;"></div>'
                    f'</div>'
                )
                if st.button("💧 +1 Glass (250ml)", key="dash_add_water", use_container_width=True):
                    api_post("/api/water/log", {"amount_ml": 250})
                    st.toast("Logged 250ml water intake!", icon="💧")
                    st.rerun()

        # MINI CARD B: UPCOMING CHALLENGE
        with mini_c2:
            with st.container(border=True):
                is_joined = t.get("challenge_joined", False)
                badge_class = "badge-emerald" if is_joined else "badge-dark"
                badge_text = "✓ Joined" if is_joined else "⚡ Active"
                btn_label = "Leave Challenge" if is_joined else "Join Challenge"

                render_html(
                    f'<div style="display: flex; justify-content: space-between; align-items: center;">'
                    f'<span class="metric-label" style="font-size: 0.75rem;">Challenge</span>'
                    f'<span class="badge-pill {badge_class}" style="font-size: 0.7rem; padding: 2px 6px;">{badge_text}</span>'
                    f'</div>'
                    f'<div style="font-size: 1.05rem; font-weight: 700; color: #0F172A; margin: 4px 0;">'
                    f'Weekend Walk 🚶‍♂️'
                    f'</div>'
                    f'<div style="font-size: 0.78rem; color: #64748B; margin-bottom: 10px;">'
                    f'Target: 25,000 steps together'
                    f'</div>'
                )
                if st.button(btn_label, key="toggle_challenge_btn", use_container_width=True):
                    res = api_post("/api/challenge/toggle", {"challenge_name": "Weekend Walk"})
                    if res and res.get("joined"):
                        st.toast("Joined Weekend Walk Challenge!", icon="🎉")
                    else:
                        st.toast("Left challenge.", icon="👋")
                    st.rerun()


# =========================================================
# MODULE 2: WATER TRACKER
# =========================================================

elif module == "💧 Water Tracker":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Water Tracker</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Monitor your daily hydration goal (2,000 ml / 8 glasses).</p>'
        '</div>'
    )

    today_str = datetime.date.today().strftime("%Y-%m-%d")
    logs = api_get("/api/water/logs", {"date": today_str}) or []
    total_ml = sum(l["amount_ml"] for l in logs)
    total_glasses = round(total_ml / 250.0, 1)

    c_left, c_right = st.columns([1.2, 1.8])

    with c_left:
        with st.container(border=True):
            render_html(
                f'<div style="text-align: center; padding: 10px 0;">'
                f'<span class="badge-pill badge-cyan" style="margin-bottom: 12px;">💧 Daily Goal: 2,000 ml</span>'
                f'<div style="font-size: 2.8rem; font-weight: 800; color: #0284C7; line-height: 1.1;">{total_ml:,} '
                f'<span style="font-size: 1.2rem; color: #64748B;">ml</span></div>'
                f'<div style="color: #64748B; font-size: 1rem; margin-top: 4px; font-weight: 600;">{total_glasses} / 8.0 Glasses</div>'
                f'</div>'
            )

            # Locked Donut Chart
            fig_donut = go.Figure(
                data=[
                    go.Pie(
                        labels=["Consumed", "Remaining"],
                        values=[total_ml, max(0, 2000 - total_ml)],
                        hole=0.75,
                        marker=dict(colors=["#0EA5E9", "#E2E8F0"]),
                        textinfo="none",
                        hoverinfo="none",
                    )
                ]
            )
            fig_donut.update_layout(
                height=180,
                margin=dict(l=10, r=10, t=10, b=10),
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                dragmode=False,
            )
            st.plotly_chart(fig_donut, use_container_width=True, config=PLOT_CONFIG)

            render_html('<p style="font-weight: 700; color: #0F172A; margin: 8px 0 6px 0;">Quick Add</p>')
            q1, q2, q3 = st.columns(3)
            with q1:
                if st.button("+250 ml\n(1 Glass)", key="w250", use_container_width=True):
                    api_post("/api/water/log", {"amount_ml": 250})
                    st.toast("Added 250ml hydration!", icon="💧")
                    st.rerun()
            with q2:
                if st.button("+500 ml\n(2 Glasses)", key="w500", use_container_width=True):
                    api_post("/api/water/log", {"amount_ml": 500})
                    st.toast("Added 500ml hydration!", icon="💧")
                    st.rerun()
            with q3:
                if st.button("+750 ml\n(Bottle)", key="w750", use_container_width=True):
                    api_post("/api/water/log", {"amount_ml": 750})
                    st.toast("Added 750ml hydration!", icon="💧")
                    st.rerun()

    with c_right:
        with st.container(border=True):
            render_html('<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 16px 0;">Log Custom Hydration</h3>')

            with st.form("custom_water_form"):
                w_col1, w_col2 = st.columns(2)
                with w_col1:
                    custom_ml = st.number_input("Amount (ml)", min_value=50, max_value=3000, value=300, step=50)
                with w_col2:
                    custom_time = st.text_input("Time (HH:MM)", value=datetime.datetime.now().strftime("%H:%M"))

                if st.form_submit_button("Record Hydration Intake"):
                    api_post("/api/water/log", {"amount_ml": int(custom_ml), "time": custom_time})
                    st.toast(f"Logged {custom_ml} ml successfully!", icon="💧")
                    st.rerun()

        render_html('<h4 style="font-size: 1.05rem; font-weight: 700; margin: 20px 0 10px 0;">Today\'s Logs</h4>')
        if logs:
            for l in logs:
                c_info, c_del = st.columns([4, 1])
                with c_info:
                    render_html(
                        f'<div class="history-row" style="margin-bottom: 6px;">'
                        f'<div>'
                        f'<b style="color: #0284C7;">💧 {l["amount_ml"]} ml</b>'
                        f'<span style="color: #64748B; font-size: 0.85rem; margin-left: 8px;">({l["glasses"]} glasses)</span>'
                        f'</div>'
                        f'<span class="badge-pill badge-dark" style="font-size: 0.75rem;">{l["time"]}</span>'
                        f'</div>'
                    )
                with c_del:
                    if st.button("Delete", key=f"del_w_{l['id']}", use_container_width=True):
                        api_delete(f"/api/water/logs/{l['id']}")
                        st.toast("Water entry deleted.", icon="🗑️")
                        st.rerun()
        else:
            st.info("No water logged yet today.")


# =========================================================
# MODULE 3: ACTIVITY TRACKER (MET CALCULATIONS)
# =========================================================

elif module == "🏃 Activity Tracker":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Activity Tracker</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Automatic MET-based calorie burn calculation and step synchronization.</p>'
        '</div>'
    )

    act_col1, act_col2 = st.columns([1.4, 1.6])

    with act_col1:
        with st.container(border=True):
            render_html('<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 16px 0;">Record Workout</h3>')

            with st.form("activity_form"):
                act_type = st.selectbox(
                    "Activity Type",
                    ["Running", "Walking", "Cycling", "Gym Strength", "Swimming", "Yoga", "Other"],
                )
                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    duration = st.number_input("Duration (Minutes)", min_value=5, max_value=360, value=30, step=5)
                with col_d2:
                    intensity = st.selectbox("Intensity", ["Low", "Moderate", "High"], index=1)

                col_s1, col_s2 = st.columns(2)
                with col_s1:
                    steps_input = st.number_input("Steps Added (0 for auto-estimate)", min_value=0, max_value=50000, value=0, step=100)
                with col_s2:
                    act_time = st.text_input("Time (HH:MM)", value=datetime.datetime.now().strftime("%H:%M"))

                notes = st.text_input("Workout Notes", placeholder="e.g., Morning sprint interval at stadium")

                if st.form_submit_button("Log Workout"):
                    payload = {
                        "activity_type": act_type,
                        "duration_min": int(duration),
                        "intensity": intensity,
                        "steps": int(steps_input),
                        "time": act_time,
                        "notes": notes,
                    }
                    res = api_post("/api/activity/log", payload)
                    if res:
                        st.toast(f"Logged! Burned {res['calories_burned']} kcal ({res['steps']:,} steps).", icon="🏃")
                        st.rerun()

    with act_col2:
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        act_logs = api_get("/api/activity/logs", {"date": today_str}) or []
        today_act_cals = sum(a["calories_burned"] for a in act_logs)
        today_act_steps = sum(a["steps"] for a in act_logs)

        with st.container(border=True):
            render_html(
                f'<div class="metric-header">'
                f'<span class="metric-label">Today\'s Workout Output</span>'
                f'<span class="badge-pill badge-emerald">Live MET Engine</span>'
                f'</div>'
                f'<div style="display: flex; gap: 24px; margin-top: 8px;">'
                f'<div>'
                f'<div style="font-size: 1.8rem; font-weight: 800; color: #10B981;">{today_act_cals:,.0f} <span style="font-size: 1rem; color: #64748B;">kcal</span></div>'
                f'<span style="font-size: 0.8rem; color: #64748B; font-weight: 600;">ACTIVE BURN</span>'
                f'</div>'
                f'<div>'
                f'<div style="font-size: 1.8rem; font-weight: 800; color: #0F172A;">{today_act_steps:,}</div>'
                f'<span style="font-size: 0.8rem; color: #64748B; font-weight: 600;">ACTIVITY STEPS</span>'
                f'</div>'
                f'</div>'
            )

        render_html('<h4 style="font-size: 1.05rem; font-weight: 700; margin: 16px 0 10px 0;">Today\'s Activities</h4>')
        if act_logs:
            for a in act_logs:
                c_card, c_del = st.columns([4, 1])
                with c_card:
                    render_html(
                        f'<div class="history-row" style="margin-bottom: 6px;">'
                        f'<div>'
                        f'<b style="color: #0F172A;">{a["activity_type"]}</b> ({a["intensity"]})'
                        f'<div style="font-size: 0.82rem; color: #64748B; margin-top: 2px;">'
                        f'{a["duration_min"]} mins · {a["steps"]:,} steps {("· " + a["notes"]) if a.get("notes") else ""}'
                        f'</div></div>'
                        f'<span class="badge-pill badge-mint" style="font-size: 0.8rem;">-{a["calories_burned"]} kcal</span>'
                        f'</div>'
                    )
                with c_del:
                    if st.button("Delete", key=f"del_a_{a['id']}", use_container_width=True):
                        api_delete(f"/api/activity/logs/{a['id']}")
                        st.toast("Activity entry deleted.", icon="🗑️")
                        st.rerun()
        else:
            st.info("No workouts logged yet today.")


# =========================================================
# MODULE 4: FOOD TRACKER (EXTERNAL API & OFFLINE FALLBACK)
# =========================================================

elif module == "🥗 Food Tracker":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Food & Nutrition Tracker</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">'
        'Live Open Food Facts API lookup with intelligent 32+ item verified fallback database.'
        '</p>'
        '</div>'
    )

    food_col1, food_col2 = st.columns([1.5, 1.5])

    with food_col1:
        with st.container(border=True):
            render_html('<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 12px 0;">Search Nutritional Database</h3>')

            search_query = st.text_input("Enter Food or Ingredient", value="Paneer", placeholder="e.g. Oats, Banana, Chicken, Rice, Dal...")

            if st.button("Search Nutrition", key="search_food_btn"):
                st.session_state["food_search_term"] = search_query

            active_term = st.session_state.get("food_search_term", search_query)
            search_res = api_get("/api/food/search", {"query": active_term}) if active_term else None

            if search_res and search_res.get("results"):
                badge_color = "badge-emerald" if search_res["source"] == "Open Food Facts" else "badge-indigo"
                render_html(
                    f'<div style="margin: 12px 0 14px 0; display: flex; justify-content: space-between; align-items: center;">'
                    f'<span style="font-weight: 600; color: #64748B; font-size: 0.85rem;">Found {search_res["count"]} results for "{search_res["query"]}"</span>'
                    f'<span class="badge-pill {badge_color}">{search_res["source"]}</span>'
                    f'</div>'
                )

                item_names = [f"{r['food_name']} ({r['calories']} kcal / {r['serving_size']})" for r in search_res["results"]]
                selected_idx = st.selectbox("Select product to log:", range(len(item_names)), format_func=lambda i: item_names[i])
                chosen_item = search_res["results"][selected_idx]

                render_html(
                    f'<div style="background: #FAFAFA; border: 1px dashed #CBD5E1; border-radius: 14px; padding: 14px; margin: 12px 0;">'
                    f'<h4 style="margin: 0 0 6px 0; color: #0F172A;">{chosen_item["food_name"]}</h4>'
                    f'<div style="display: flex; gap: 14px; font-size: 0.85rem; color: #475569;">'
                    f'<div>⚡ <b>{chosen_item["calories"]}</b> kcal</div>'
                    f'<div>🍗 P: <b>{chosen_item["protein"]}g</b></div>'
                    f'<div>🌾 C: <b>{chosen_item["carbs"]}g</b></div>'
                    f'<div>🥑 F: <b>{chosen_item["fat"]}g</b></div>'
                    f'</div></div>'
                )

                with st.form("log_meal_form"):
                    meal_type = st.selectbox("Meal Category", ["Breakfast", "Lunch", "Dinner", "Snack"], index=1)
                    serving_mult = st.number_input("Serving Portion Multiplier", min_value=0.25, max_value=10.0, value=1.0, step=0.25)
                    meal_time = st.text_input("Meal Time", value=datetime.datetime.now().strftime("%H:%M"))

                    if st.form_submit_button("Log Meal to HealthTrack"):
                        payload = {
                            "food_name": chosen_item["food_name"],
                            "meal_type": meal_type,
                            "serving_size": f"{chosen_item['serving_size']} x{serving_mult}",
                            "calories": round(chosen_item["calories"] * serving_mult, 1),
                            "protein": round(chosen_item["protein"] * serving_mult, 1),
                            "carbs": round(chosen_item["carbs"] * serving_mult, 1),
                            "fat": round(chosen_item["fat"] * serving_mult, 1),
                            "source": chosen_item["source"],
                            "time": meal_time,
                        }
                        api_post("/api/food/log", payload)
                        st.toast(f"Logged {chosen_item['food_name']} to {meal_type}!", icon="🥗")
                        st.rerun()

    with food_col2:
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        food_logs = api_get("/api/food/logs", {"date": today_str}) or []

        tot_cal = sum(f["calories"] for f in food_logs)
        tot_p = sum(f["protein"] for f in food_logs)
        tot_c = sum(f["carbs"] for f in food_logs)
        tot_f = sum(f["fat"] for f in food_logs)

        with st.container(border=True):
            render_html(
                f'<div class="metric-header">'
                f'<span class="metric-label">Today\'s Nutrition</span>'
                f'<span class="badge-pill badge-emerald">{tot_cal:,.0f} kcal</span>'
                f'</div>'
                f'<div style="display: flex; justify-content: space-between; margin-top: 10px;">'
                f'<div><div style="font-size: 1.3rem; font-weight: 700; color: #10B981;">{tot_p:.1f}g</div><span style="font-size: 0.75rem; color: #64748B;">PROTEIN</span></div>'
                f'<div><div style="font-size: 1.3rem; font-weight: 700; color: #3B82F6;">{tot_c:.1f}g</div><span style="font-size: 0.75rem; color: #64748B;">CARBS</span></div>'
                f'<div><div style="font-size: 1.3rem; font-weight: 700; color: #F59E0B;">{tot_f:.1f}g</div><span style="font-size: 0.75rem; color: #64748B;">FAT</span></div>'
                f'</div>'
            )

        render_html('<h4 style="font-size: 1.05rem; font-weight: 700; margin: 16px 0 10px 0;">Today\'s Meals</h4>')
        if food_logs:
            for f in food_logs:
                c_entry, c_del = st.columns([4, 1])
                with c_entry:
                    render_html(
                        f'<div class="history-row" style="margin-bottom: 6px;">'
                        f'<div>'
                        f'<b style="color: #0F172A;">{f["food_name"]}</b> <span class="badge-pill badge-dark" style="font-size: 0.7rem;">{f["meal_type"]}</span>'
                        f'<div style="font-size: 0.8rem; color: #64748B; margin-top: 3px;">'
                        f'{f["serving_size"]} · P: {f["protein"]}g · C: {f["carbs"]}g · F: {f["fat"]}g'
                        f'</div></div>'
                        f'<span class="badge-pill badge-mint" style="font-size: 0.8rem;">{f["calories"]} kcal</span>'
                        f'</div>'
                    )
                with c_del:
                    if st.button("Delete", key=f"del_f_{f['id']}", use_container_width=True):
                        api_delete(f"/api/food/logs/{f['id']}")
                        st.toast("Meal entry deleted.", icon="🗑️")
                        st.rerun()
        else:
            st.info("No meals logged yet today.")


# =========================================================
# MODULE 5: SLEEP TRACKER
# =========================================================

elif module == "🌙 Sleep Tracker":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Sleep Tracker</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Record sleep cycles, deep vs light sleep stages, and recovery quality.</p>'
        '</div>'
    )

    slp_col1, slp_col2 = st.columns([1.3, 1.7])

    with slp_col1:
        with st.container(border=True):
            render_html('<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 16px 0;">Record Sleep</h3>')

            with st.form("sleep_form"):
                s_bed = st.text_input("Bedtime (HH:MM)", value="23:30")
                s_wake = st.text_input("Wake Time (HH:MM)", value="07:00")
                s_deep = st.number_input("Deep Sleep (Hours)", min_value=0.0, max_value=12.0, value=2.2, step=0.1)
                s_light = st.number_input("Light Sleep (Hours)", min_value=0.0, max_value=12.0, value=5.3, step=0.1)
                s_qual = st.slider("Sleep Quality Rating (1-10)", min_value=1, max_value=10, value=9)

                if st.form_submit_button("Save Sleep Session"):
                    payload = {
                        "bedtime": s_bed,
                        "wake_time": s_wake,
                        "total_hours": round(s_deep + s_light, 1),
                        "deep_sleep_hours": s_deep,
                        "light_sleep_hours": s_light,
                        "quality_rating": int(s_qual),
                    }
                    api_post("/api/sleep/log", payload)
                    st.toast("Sleep session saved!", icon="🌙")
                    st.rerun()

    with slp_col2:
        sleep_logs = api_get("/api/sleep/logs") or []

        if sleep_logs:
            latest = sleep_logs[0]
            with st.container(border=True):
                render_html(
                    f'<div class="metric-header">'
                    f'<span class="metric-label">Last Recorded Sleep</span>'
                    f'<span class="badge-pill badge-indigo">Rating: {latest["quality_rating"]}/10</span>'
                    f'</div>'
                    f'<div class="metric-value">{latest["total_hours"]} <span style="font-size: 1.2rem; font-weight: 600; color: #64748B;">hrs</span></div>'
                    f'<div style="font-size: 0.88rem; color: #64748B; margin-top: 6px;">'
                    f'Bedtime: <b style="color: #0F172A;">{latest["bedtime"]}</b> · Wake: <b style="color: #0F172A;">{latest["wake_time"]}</b>'
                    f'</div>'
                    f'<div style="display: flex; gap: 16px; margin-top: 14px;">'
                    f'<span class="badge-pill badge-indigo">Deep Sleep: {latest["deep_sleep_hours"]}h</span>'
                    f'<span class="badge-pill badge-cyan">Light Sleep: {latest["light_sleep_hours"]}h</span>'
                    f'</div>'
                )

        render_html('<h4 style="font-size: 1.05rem; font-weight: 700; margin: 16px 0 10px 0;">Recent Sleep Sessions</h4>')
        if sleep_logs:
            for s in sleep_logs[:6]:
                c_sinfo, c_sdel = st.columns([4, 1])
                with c_sinfo:
                    render_html(
                        f'<div class="history-row" style="margin-bottom: 6px;">'
                        f'<div>'
                        f'<b style="color: #0F172A;">{s["date"]}</b> · {s["total_hours"]} hrs ({s["quality_rating"]}/10)'
                        f'<div style="font-size: 0.8rem; color: #64748B; margin-top: 2px;">'
                        f'Deep: {s["deep_sleep_hours"]}h · Light: {s["light_sleep_hours"]}h · {s["bedtime"]} - {s["wake_time"]}'
                        f'</div></div>'
                        f'<span class="badge-pill badge-indigo" style="font-size: 0.75rem;">🌙 Quality {s["quality_rating"]}</span>'
                        f'</div>'
                    )
                with c_sdel:
                    if st.button("Delete", key=f"del_s_{s['id']}", use_container_width=True):
                        api_delete(f"/api/sleep/logs/{s['id']}")
                        st.toast("Sleep entry deleted.", icon="🗑️")
                        st.rerun()


# =========================================================
# MODULE 6: HISTORY & CSV EXPORT
# =========================================================

elif module == "📜 History":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">History Log</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Review, filter, and export health records across all categories.</p>'
        '</div>'
    )

    filter_c1, filter_c2, filter_c3 = st.columns([1.5, 2, 1.5])
    with filter_c1:
        cat_filter = st.selectbox("Category Filter", ["All", "Food", "Activity", "Water", "Sleep"])
    with filter_c2:
        search_filter = st.text_input("Filter by Keyword", placeholder="e.g. Oats, Running, Morning...")

    all_history = api_get("/api/history/all", {"category": cat_filter}) or []

    if search_filter:
        s_lower = search_filter.lower()
        all_history = [
            h for h in all_history
            if s_lower in h["title"].lower() or s_lower in h["details"].lower() or s_lower in h["date"]
        ]

    with filter_c3:
        if all_history:
            df_export = pd.DataFrame(all_history)[["date", "time", "category", "title", "details", "metric"]]
            csv_data = df_export.to_csv(index=False)
            st.download_button(
                label="📥 Export to CSV",
                data=csv_data,
                file_name=f"healthtrack_export_{datetime.date.today()}.csv",
                mime="text/csv",
                use_container_width=True,
            )

    render_html(f'<p style="color: #64748B; font-size: 0.88rem; margin: 12px 0;">Showing <b>{len(all_history)}</b> total entries</p>')

    if all_history:
        for item in all_history[:35]:
            badge_map = {
                "Food": "badge-mint",
                "Activity": "badge-emerald",
                "Water": "badge-cyan",
                "Sleep": "badge-indigo",
            }
            c_badge = badge_map.get(item["category"], "badge-dark")

            render_html(
                f'<div class="history-row">'
                f'<div style="flex: 1;">'
                f'<div style="display: flex; align-items: center; gap: 8px;">'
                f'<span class="badge-pill {c_badge}">{item["category"]}</span>'
                f'<b style="color: #0F172A;">{item["title"]}</b>'
                f'</div>'
                f'<div style="font-size: 0.82rem; color: #64748B; margin-top: 4px;">{item["details"]}</div>'
                f'</div>'
                f'<div style="text-align: right;">'
                f'<b style="color: #0F172A; font-size: 1.05rem;">{item["metric"]}</b>'
                f'<div style="font-size: 0.75rem; color: #94A3B8;">{item["date"]} · {item["time"]}</div>'
                f'</div>'
                f'</div>'
            )
    else:
        st.info("No records matched the filter criteria.")


# =========================================================
# MODULE 7: MULTI-WEEK ANALYTICS
# =========================================================

elif module == "📈 Analytics":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Health Analytics & Trends</h1>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">Longitudinal correlations between calorie balance, macros, and sleep recovery.</p>'
        '</div>'
    )

    trends = api_get("/api/analytics/trends", {"days": 14})

    if trends:
        an_col1, an_col2 = st.columns([1.7, 1.3])

        # TREND 1: CALORIE INTAKE VS CALORIES BURNED
        with an_col1:
            with st.container(border=True):
                render_html(
                    '<div class="metric-header" style="margin-bottom: 4px;">'
                    '<div>'
                    '<span class="metric-label">Energy Balance</span>'
                    '<h3 style="margin: 2px 0 0 0; font-size: 1.15rem; font-weight: 700; color: #0F172A;">Intake vs Burned (14 Days)</h3>'
                    '</div>'
                    '<span class="badge-pill badge-emerald">Surplus/Deficit</span>'
                    '</div>'
                )

                max_energy = max(max(trends["calorie_intake"]), max(trends["calorie_burned"]))
                fig_bal = go.Figure()
                fig_bal.add_trace(
                    go.Bar(
                        x=trends["days_short"],
                        y=trends["calorie_intake"],
                        name="Intake (kcal)",
                        marker_color="#F59E0B",
                    )
                )
                fig_bal.add_trace(
                    go.Scatter(
                        x=trends["days_short"],
                        y=trends["calorie_burned"],
                        name="Burned (kcal)",
                        mode="lines+markers",
                        line=dict(color="#10B981", width=3, shape="spline"),
                        marker=dict(size=6, color="#059669"),
                    )
                )
                fig_bal.update_layout(
                    height=270,
                    margin=dict(l=8, r=8, t=10, b=10),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    dragmode=False,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    xaxis=dict(showgrid=False, linecolor="#E6ECEA", fixedrange=True, tickfont=dict(size=10, color="#64748B")),
                    yaxis=dict(showgrid=True, gridcolor="#F1F5F9", fixedrange=True, range=[0, max_energy * 1.20], tickfont=dict(size=10, color="#64748B")),
                )
                st.plotly_chart(fig_bal, use_container_width=True, config=PLOT_CONFIG)

        # TREND 2: MACRONUTRIENT DISTRIBUTION
        with an_col2:
            with st.container(border=True):
                render_html(
                    '<div class="metric-header" style="margin-bottom: 4px;">'
                    '<div>'
                    '<span class="metric-label">Macro Composition</span>'
                    '<h3 style="margin: 2px 0 0 0; font-size: 1.15rem; font-weight: 700; color: #0F172A;">Aggregate Nutrition</h3>'
                    '</div>'
                    '<span class="badge-pill badge-indigo">14-Day Ratio</span>'
                    '</div>'
                )

                m = trends["macros"]
                fig_macro = go.Figure(
                    data=[
                        go.Pie(
                            labels=["Protein", "Carbs", "Fat"],
                            values=[m["protein"], m["carbs"], m["fat"]],
                            hole=0.68,
                            marker=dict(colors=["#10B981", "#3B82F6", "#F59E0B"]),
                            textinfo="percent+label",
                            textfont=dict(size=11),
                        )
                    ]
                )
                fig_macro.update_layout(
                    height=270,
                    margin=dict(l=10, r=10, t=10, b=10),
                    showlegend=False,
                    paper_bgcolor="#FFFFFF",
                    dragmode=False,
                )
                st.plotly_chart(fig_macro, use_container_width=True, config=PLOT_CONFIG)

        # TREND 3: HYDRATION VS SLEEP DURATION CORRELATION
        with st.container(border=True):
            render_html(
                '<div class="metric-header" style="margin-bottom: 4px;">'
                '<div>'
                '<span class="metric-label">Correlation Study</span>'
                '<h3 style="margin: 2px 0 0 0; font-size: 1.15rem; font-weight: 700; color: #0F172A;">Hydration vs Sleep Duration</h3>'
                '</div>'
                '<span class="badge-pill badge-cyan">Wellness Insights</span>'
                '</div>'
            )

            max_water = max(trends["hydration_ml"]) if trends["hydration_ml"] else 2000
            max_sleep = max(trends["sleep_hours"]) if trends["sleep_hours"] else 8

            fig_corr = go.Figure()
            fig_corr.add_trace(
                go.Scatter(
                    x=trends["days_short"],
                    y=trends["hydration_ml"],
                    name="Water (ml)",
                    mode="lines+markers",
                    line=dict(color="#0EA5E9", width=2.5, shape="spline"),
                    marker=dict(size=5),
                    yaxis="y",
                )
            )
            fig_corr.add_trace(
                go.Scatter(
                    x=trends["days_short"],
                    y=trends["sleep_hours"],
                    name="Sleep (hrs)",
                    mode="lines+markers",
                    line=dict(color="#6366F1", width=2.5, shape="spline"),
                    marker=dict(size=5),
                    yaxis="y2",
                )
            )
            fig_corr.update_layout(
                height=250,
                margin=dict(l=8, r=8, t=10, b=10),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                dragmode=False,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis=dict(showgrid=False, linecolor="#E6ECEA", fixedrange=True, tickfont=dict(size=11, color="#64748B")),
                yaxis=dict(title="Water (ml)", showgrid=True, gridcolor="#F1F5F9", fixedrange=True, range=[0, max_water * 1.25], tickfont=dict(size=10, color="#0EA5E9")),
                yaxis2=dict(title="Sleep (hrs)", overlaying="y", side="right", showgrid=False, fixedrange=True, range=[0, max_sleep * 1.35], tickfont=dict(size=10, color="#6366F1")),
            )
            st.plotly_chart(fig_corr, use_container_width=True, config=PLOT_CONFIG)


# =========================================================
# MODULE 8: ADMIN & MANUAL DATA ENTRY STUDIO
# =========================================================

elif module == "⚙️ Admin & Manual Studio":
    render_html(
        '<div style="margin-bottom: 20px;">'
        '<div style="display: flex; align-items: center; gap: 10px;">'
        '<h1 style="font-size: 1.9rem; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em;">Admin & Manual Data Entry Studio</h1>'
        '<span class="badge-pill badge-rose">Showcase Control Center</span>'
        '</div>'
        '<p style="color: #64748B; font-size: 0.95rem; margin: 4px 0 0 0;">'
        'Live KPI override studio, custom food catalog injection, and telemetry simulation controls for judges.'
        '</p>'
        '</div>'
    )

    if "admin_authenticated" not in st.session_state:
        st.session_state["admin_authenticated"] = False

    if not st.session_state["admin_authenticated"]:
        with st.container(border=True):
            render_html(
                '<div style="text-align: center; padding: 10px 0;">'
                '<span class="badge-pill badge-dark" style="margin-bottom: 12px;">🔒 Security Check</span>'
                '<h3 style="margin: 4px 0 8px 0; color: #0F172A;">Unlock Admin Studio</h3>'
                '<p style="color: #64748B; font-size: 0.88rem; margin-bottom: 16px;">'
                'Enter Demo PIN (<b>1234</b>) or click below to unlock full judge demonstration privileges.'
                '</p>'
                '</div>'
            )
            pin_col1, pin_col2 = st.columns([1, 1])
            with pin_col1:
                entered_pin = st.text_input("Enter PIN", type="password", value="1234")
                if st.button("Unlock with PIN", use_container_width=True):
                    if entered_pin == "1234":
                        st.session_state["admin_authenticated"] = True
                        st.toast("Admin Studio unlocked!", icon="🔓")
                        st.rerun()
                    else:
                        st.error("Invalid PIN")
            with pin_col2:
                render_html("<div style='height: 28px;'></div>")
                if st.button("⚡ 1-Click Showcase Demo Unlock", use_container_width=True):
                    st.session_state["admin_authenticated"] = True
                    st.toast("Admin Studio unlocked for showcase!", icon="🔓")
                    st.rerun()
        st.stop()

    tab_kpi, tab_food, tab_controls = st.tabs([
        "🎯 Live Dashboard KPI Override",
        "🍲 Custom Food & Backdated Entry",
        "🛠️ Demo Database & Judge Telemetry",
    ])

    # TAB A: LIVE DASHBOARD KPI OVERRIDE
    with tab_kpi:
        with st.container(border=True):
            render_html(
                '<div style="margin-bottom: 12px;">'
                '<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 4px 0;">Dynamic KPI Override Engine</h3>'
                '<p style="font-size: 0.86rem; color: #64748B; margin: 0;">'
                'Type or slide values below to immediately rewrite today\'s (or any date\'s) live dashboard metrics during your demonstration.'
                '</p>'
                '</div>'
            )

            with st.form("kpi_override_form"):
                ov_date = st.date_input("Target Date", value=datetime.date.today())

                c_k1, c_k2 = st.columns(2)
                with c_k1:
                    ov_steps = st.number_input("Steps (e.g. 10,500)", min_value=0, max_value=60000, value=10500, step=250)
                    ov_cals_burn = st.number_input("Total Calories Burned (kcal)", min_value=0.0, max_value=6000.0, value=1450.0, step=50.0)
                    ov_cals_act = st.number_input("Active Burn (kcal)", min_value=0.0, max_value=4000.0, value=950.0, step=50.0)
                    ov_act_min = st.number_input("Active Minutes", min_value=0, max_value=400, value=65, step=5)

                with c_k2:
                    ov_hr_avg = st.slider("Average Heart Rate (bpm)", min_value=45, max_value=160, value=74)
                    ov_hr_rest = st.slider("Resting Heart Rate (bpm)", min_value=40, max_value=100, value=58)
                    ov_hr_peak = st.slider("Peak Heart Rate (bpm)", min_value=80, max_value=210, value=135)
                    ov_water_gl = st.slider("Water Intake (Glasses)", min_value=0.0, max_value=16.0, value=8.0, step=0.5)
                    ov_sleep_hrs = st.slider("Sleep Hours", min_value=0.0, max_value=14.0, value=8.2, step=0.1)

                if st.form_submit_button("🚀 Push Live to Dashboard"):
                    payload = {
                        "date": ov_date.strftime("%Y-%m-%d"),
                        "steps": int(ov_steps),
                        "calories_burned": float(ov_cals_burn),
                        "calories_active": float(ov_cals_act),
                        "heart_rate_avg": int(ov_hr_avg),
                        "heart_rate_resting": int(ov_hr_rest),
                        "heart_rate_peak": int(ov_hr_peak),
                        "active_minutes": int(ov_act_min),
                        "water_glasses": float(ov_water_gl),
                        "sleep_hours": float(ov_sleep_hrs),
                    }
                    res = api_post("/api/admin/override", payload)
                    if res:
                        st.toast("Dashboard KPIs successfully overridden live!", icon="🚀")
                        st.success(f"Overrode metrics for {ov_date}! Steps: {ov_steps:,} | Burned: {ov_cals_burn} kcal | Water: {ov_water_gl} glasses.")
                        time.sleep(0.5)
                        st.rerun()

    # TAB B: CUSTOM FOOD & BACKDATED ENTRY
    with tab_food:
        f_sub1, f_sub2 = st.columns(2)

        with f_sub1:
            with st.container(border=True):
                render_html(
                    '<h3 style="font-size: 1.1rem; font-weight: 700; color: #0F172A; margin: 0 0 6px 0;">Add Custom Food to Database</h3>'
                    '<p style="font-size: 0.82rem; color: #64748B; margin-bottom: 12px;">Injected items immediately show up in the live search bar.</p>'
                )
                with st.form("custom_food_admin_form"):
                    cf_name = st.text_input("Food Name", value="Superfood Energy Bowl")
                    cf_serv = st.text_input("Serving Size", value="1 bowl (200g)")
                    cf_cals = st.number_input("Calories (kcal)", min_value=0.0, max_value=3000.0, value=350.0, step=10.0)
                    cf_prot = st.number_input("Protein (g)", min_value=0.0, max_value=200.0, value=28.0, step=1.0)
                    cf_carb = st.number_input("Carbohydrates (g)", min_value=0.0, max_value=300.0, value=45.0, step=1.0)
                    cf_fat = st.number_input("Fat (g)", min_value=0.0, max_value=150.0, value=7.0, step=1.0)

                    if st.form_submit_button("Save to Custom Food Catalog"):
                        payload = {
                            "food_name": cf_name,
                            "serving_size": cf_serv,
                            "calories": float(cf_cals),
                            "protein": float(cf_prot),
                            "carbs": float(cf_carb),
                            "fat": float(cf_fat),
                        }
                        api_post("/api/admin/custom-food", payload)
                        st.toast(f"Added {cf_name} to local database!", icon="🍲")
                        st.rerun()

        with f_sub2:
            with st.container(border=True):
                render_html(
                    '<h3 style="font-size: 1.1rem; font-weight: 700; color: #0F172A; margin: 0 0 6px 0;">Log Backdated Meal / Activity</h3>'
                    '<p style="font-size: 0.82rem; color: #64748B; margin-bottom: 12px;">Insert entries into past dates to test trend curves.</p>'
                )
                with st.form("backdate_entry_form"):
                    bd_date = st.date_input("Date", value=datetime.date.today() - datetime.timedelta(days=1))
                    bd_type = st.selectbox("Record Type", ["Meal", "Workout"])
                    bd_title = st.text_input("Item Name / Workout", value="Post-Workout Whey Protein & Banana")
                    bd_cals = st.number_input("Calories", value=280.0, step=10.0)

                    if st.form_submit_button("Insert Backdated Record"):
                        bd_date_str = bd_date.strftime("%Y-%m-%d")
                        if bd_type == "Meal":
                            api_post("/api/food/log", {
                                "food_name": bd_title,
                                "meal_type": "Snack",
                                "serving_size": "1 serving",
                                "calories": float(bd_cals),
                                "protein": 25.0,
                                "carbs": 30.0,
                                "fat": 3.0,
                                "date": bd_date_str,
                            })
                        else:
                            api_post("/api/activity/log", {
                                "activity_type": "Running",
                                "duration_min": 30,
                                "intensity": "Moderate",
                                "steps": 3500,
                                "date": bd_date_str,
                            })
                        st.toast(f"Backdated {bd_type} record saved!", icon="📅")
                        st.rerun()

    # TAB C: DEMO CONTROLS & JUDGE TELEMETRY
    with tab_controls:
        with st.container(border=True):
            render_html(
                '<div style="margin-bottom: 12px;">'
                '<h3 style="font-size: 1.15rem; font-weight: 700; color: #0F172A; margin: 0 0 4px 0;">Demo Lifecycle & Sensor Simulation</h3>'
                '<p style="font-size: 0.86rem; color: #64748B; margin: 0;">'
                'One-click database controls designed for live presentations and examiner verification.'
                '</p>'
                '</div>'
            )

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button("🔄 Re-Seed 14 Days Showcase Data", use_container_width=True):
                    api_post("/api/admin/reseed", {})
                    st.toast("Database reseeded to pristine 14-day state!", icon="🎉")
                    st.success("Reseeded 14 days of realistic logs ending today.")
                    time.sleep(0.5)
                    st.rerun()
            with b2:
                if st.button("⚡ Inject Live Activity Spike", use_container_width=True):
                    res = api_post("/api/admin/simulate-sync", {})
                    if res:
                        st.toast(res.get("message", "Sensor synchronized!"), icon="⚡")
                        st.info(f"Wearable Telemetry Sync: Added +{res['spiked_steps']:,} steps and +{res['spiked_calories']} kcal to today's dashboard.")
                        time.sleep(0.5)
                        st.rerun()
            with b3:
                if st.button("🗑️ Clear All Records", use_container_width=True):
                    api_post("/api/admin/clear", {})
                    st.toast("Database cleared.", icon="🗑️")
                    st.warning("All records wiped.")
                    time.sleep(0.5)
                    st.rerun()

        st.markdown("---")
        render_html('<h4 style="font-size: 1.05rem; font-weight: 700; color: #0F172A;">Live Judge Inspection Console</h4>')

        sys_stats = api_get("/api/admin/system-stats")
        if sys_stats:
            counts = sys_stats.get("table_counts", {})
            render_html(
                f'<div style="display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 16px;">'
                f'<span class="badge-pill badge-emerald">Daily Metrics: {counts.get("daily_metrics", 0)} rows</span>'
                f'<span class="badge-pill badge-cyan">Water Logs: {counts.get("water_logs", 0)} rows</span>'
                f'<span class="badge-pill badge-mint">Activity Logs: {counts.get("activity_logs", 0)} rows</span>'
                f'<span class="badge-pill badge-amber">Food Logs: {counts.get("food_logs", 0)} rows</span>'
                f'<span class="badge-pill badge-indigo">Sleep Logs: {counts.get("sleep_logs", 0)} rows</span>'
                f'<span class="badge-pill badge-dark">Custom Foods: {counts.get("custom_food_catalog", 0)} rows</span>'
                f'</div>'
            )

        with st.expander("🔍 View Raw Backend JSON Telemetry"):
            st.json(api_get("/api/dashboard/stats"))
