"""
HealthTrack - Master One-Click Showcase Runner
Boots the FastAPI backend on port 8000, polls until /health is ready,
and automatically launches the Streamlit frontend on port 8501 (0.0.0.0 for phone/tablet access).
"""

import os
import sys
import time
import signal
import socket
import subprocess
from typing import Optional
import urllib.request
import json

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
FRONTEND_PORT = 8501
HEALTH_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}/health"


def get_local_ip() -> str:
    """Discover the routable local Wi-Fi network IP for mobile device access."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


LOCAL_IP = get_local_ip()

BANNER = f"""
\033[1;32m
╔══════════════════════════════════════════════════════════════════════╗
║                 💚 HEALTHTRACK VITALITY SHOWCASE 💚                  ║
║           Bespoke Vital-Pulse Emblem · Modern Emerald Bento          ║
╠══════════════════════════════════════════════════════════════════════╣
║  • Laptop Browser URL    : http://localhost:{FRONTEND_PORT}                      ║
║  • Phone/Tablet Wi-Fi URL: http://{LOCAL_IP}:{FRONTEND_PORT}                 ║
║  • Backend REST API      : http://{BACKEND_HOST}:{BACKEND_PORT}                    ║
║  • Interactive API Docs  : http://{BACKEND_HOST}:{BACKEND_PORT}/docs               ║
║  • Admin Studio Access   : http://localhost:{FRONTEND_PORT} (PIN: 1234)         ║
╚══════════════════════════════════════════════════════════════════════╝
\033[0m"""


def check_backend_health() -> bool:
    """Poll the /health endpoint to verify FastAPI is fully responsive."""
    try:
        req = urllib.request.Request(HEALTH_URL, headers={"User-Agent": "HealthTrack-Runner/1.0"})
        with urllib.request.urlopen(req, timeout=1.5) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                return data.get("status") == "healthy"
    except Exception:
        return False
    return False


def main():
    # Detect and prefer local virtual environment if current python lacks dependencies
    venv_candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv", "bin", "python3")
    if not os.path.exists(venv_candidate):
        venv_candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "bin", "python3")

    if os.path.exists(venv_candidate) and os.path.abspath(sys.executable) != os.path.abspath(venv_candidate):
        try:
            import fastapi
            import streamlit
        except ImportError:
            # Transparently re-exec with virtualenv python
            os.execv(venv_candidate, [venv_candidate] + sys.argv)

    print(BANNER)
    print("\033[1;34m[1/3] Initializing HealthTrack Database & Seeding 14-Day Metrics...\033[0m")

    # Run database initialization
    try:
        from database import init_db
        init_db()
        print("      ✓ SQLite ORM ready with 14-day populated timeline.")
    except Exception as e:
        print(f"      ! Database initialization note: {e}")

    # Launch FastAPI Backend
    print(f"\033[1;34m[2/3] Launching FastAPI Uvicorn Server on port {BACKEND_PORT}...\033[0m")
    backend_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "backend:app",
        "--host",
        BACKEND_HOST,
        "--port",
        str(BACKEND_PORT),
        "--log-level",
        "warning",
    ]

    backend_proc: Optional[subprocess.Popen] = None
    try:
        if check_backend_health():
            print(f"      ✓ Backend already active on port {BACKEND_PORT}.")
        else:
            backend_proc = subprocess.Popen(backend_cmd)

            # Wait for backend to respond to health check (up to 15 seconds)
            start_time = time.time()
            backend_ready = False
            while time.time() - start_time < 15:
                if check_backend_health():
                    backend_ready = True
                    break
                time.sleep(0.5)

            if backend_ready:
                print(f"      ✓ FastAPI REST server verified healthy ({HEALTH_URL}).")
            else:
                print("      ! Warning: Backend took longer than expected to respond. Proceeding...")

        # Launch Streamlit Frontend with --server.address 0.0.0.0
        print(f"\033[1;34m[3/3] Launching Streamlit UI on port {FRONTEND_PORT} (0.0.0.0)...\033[0m")
        print(f"\033[1;32m      ✓ Open on your Laptop : http://localhost:{FRONTEND_PORT}\033[0m")
        print(f"\033[1;32m      ✓ Open on your Mobile : http://{LOCAL_IP}:{FRONTEND_PORT}\033[0m")
        print("\033[1;32m      ✓ Press Ctrl+C to stop both services gracefully.\033[0m\n")

        streamlit_cmd = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            f"--server.port={FRONTEND_PORT}",
            "--server.address=0.0.0.0",
            "--browser.gatherUsageStats=false",
            "--theme.base=light",
            "--theme.primaryColor=#10B981",
            "--theme.backgroundColor=#F5F7F6",
            "--theme.secondaryBackgroundColor=#FFFFFF",
        ]

        def shutdown_handler(signum, frame):
            print("\n\033[1;33mShutting down HealthTrack services gracefully...\033[0m")
            if backend_proc and backend_proc.poll() is None:
                backend_proc.terminate()
                try:
                    backend_proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    backend_proc.kill()
            sys.exit(0)

        signal.signal(signal.SIGINT, shutdown_handler)
        signal.signal(signal.SIGTERM, shutdown_handler)

        subprocess.run(streamlit_cmd)

    except KeyboardInterrupt:
        pass
    finally:
        if backend_proc and backend_proc.poll() is None:
            backend_proc.terminate()
            backend_proc.wait()
        print("\033[1;32mHealthTrack services stopped cleanly.\033[0m")


if __name__ == "__main__":
    main()
