#!/usr/bin/env bash
set -e

echo "=== CV Sports Analytics — Setup ==="

# ── Python backend ────────────────────────────────────────────────────────────
echo ""
echo "1. Creating Python virtual environment..."
PYTHON_BIN="${PYTHON_BIN:-}"
if [ -z "$PYTHON_BIN" ]; then
  for candidate in python3.12 python3.11 python3.10 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
fi

if [ -z "$PYTHON_BIN" ]; then
  echo "Error: no supported Python interpreter found." >&2
  exit 1
fi

"$PYTHON_BIN" -m venv backend/.venv
source backend/.venv/bin/activate

echo "2. Installing Python dependencies..."
pip install --upgrade pip
pip install -r backend/requirements.txt

echo "3. Downloading YOLO models (first run — may take a moment)..."
python - <<'EOF'
from ultralytics import YOLO
YOLO("yolo11n.pt")       # detection
YOLO("yolo11n-pose.pt")  # pose
print("Models ready.")
EOF

deactivate

# ── Electron + React frontend ─────────────────────────────────────────────────
echo ""
echo "4. Installing Node.js dependencies..."
cd frontend
npm install
echo "5. Building renderer bundle..."
npm run build
cd ..

echo ""
echo "=== Setup complete! ==="
echo ""
echo "To run the dashboard:"
echo "  Terminal 1 (backend):  cd backend && source .venv/bin/activate && python main.py"
echo "  Terminal 2 (frontend): cd frontend && npm start"
