#!/usr/bin/env bash
# ======================================================================
#            HealthTrack Showcase Launcher (macOS & Linux)
# ======================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "======================================================================"
echo "          [HealthTrack Showcase Launcher - macOS & Linux]"
echo "======================================================================"
echo ""

# Find suitable python3 binary
if command -v python3 >/dev/null 2>&1; then
    PY_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PY_CMD="python"
else
    echo "[ERROR] Python 3 was not found on your system."
    echo "Please install Python 3.10+ from https://www.python.org/ or via brew/apt."
    exit 1
fi

# Create virtual environment if missing
if [ ! -d ".venv" ]; then
    echo "[1/3] Creating isolated Python virtual environment (.venv)..."
    $PY_CMD -m venv .venv
fi

# Activate virtual environment
# shellcheck disable=SC1091
source .venv/bin/activate

# Install / verify requirements
echo "[2/3] Checking and verifying dependencies..."
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

# Launch HealthTrack master runner
echo "[3/3] Booting HealthTrack (FastAPI + Streamlit)..."
echo ""
python run.py
