#!/usr/bin/env bash
# Travel Agent - macOS one-click startup script.
# Double-click this file in Finder (or run it) to set up and launch the app.

set -uo pipefail

# Always run from the folder this script lives in.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

echo "========================================================"
echo "  Travel Agent - Starting Up (Was made by Oleh Datsyk)"
echo "========================================================"
echo

fail() {
    echo
    echo "ERROR: $1"
    echo "See INSTRUCTION.md for a full step-by-step guide."
    echo
    read -r -p "Press Enter to close this window..."
    exit 1
}

# ---------------------------------------------------------------
# 1. Check Python is installed
# ---------------------------------------------------------------
echo "[1/7] Checking for Python..."
PYTHON_BIN=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="python"
else
    fail "Python was not found. Install Python 3.12+ from https://www.python.org/downloads/ (or 'brew install python3') and try again."
fi
"$PYTHON_BIN" --version
echo "  Python found ($PYTHON_BIN)."
echo

# ---------------------------------------------------------------
# 2. Create virtual environment if missing
# ---------------------------------------------------------------
echo "[2/7] Checking for virtual environment..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "  No virtual environment found. Creating one now..."
    "$PYTHON_BIN" -m venv .venv || fail "Failed to create the virtual environment."
    echo "  Virtual environment created."
else
    echo "  Virtual environment already exists."
fi
echo

# ---------------------------------------------------------------
# 3. Activate virtual environment
# ---------------------------------------------------------------
echo "[3/7] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate" || fail "Failed to activate the virtual environment."
echo "  Activated."
echo

# ---------------------------------------------------------------
# 4. Install dependencies if missing
# ---------------------------------------------------------------
echo "[4/7] Checking dependencies..."
if ! python -c "import fastapi, uvicorn, openai, pydantic, httpx" >/dev/null 2>&1; then
    echo "  Installing dependencies from requirements.txt (this may take a minute)..."
    pip install --upgrade pip >/dev/null
    pip install -r requirements.txt || fail "Failed to install dependencies. Check your internet connection."
    echo "  Dependencies installed."
else
    echo "  Dependencies already installed."
fi
echo

# ---------------------------------------------------------------
# 5. Verify .env file exists
# ---------------------------------------------------------------
echo "[5/7] Checking for .env configuration file..."
if [ ! -f ".env" ]; then
    echo "  No .env file found. Creating one from .env.example..."
    cp ".env.example" ".env"
    echo
    echo "------------------------------------------------------------"
    echo "  ACTION NEEDED: Open the new '.env' file in VS Code and set"
    echo "  your OPENAI_API_KEY before using the chat feature."
    echo "  See INSTRUCTION.md, section 'Obtaining API keys'."
    echo "------------------------------------------------------------"
    echo
else
    echo "  .env file found."
fi
echo

# ---------------------------------------------------------------
# 6. Warn if the API key still looks unset
# ---------------------------------------------------------------
echo "[6/7] Checking API key configuration..."
if grep -q "OPENAI_API_KEY=sk-your-key-here" ".env" 2>/dev/null; then
    echo
    echo "  NOTE: OPENAI_API_KEY in .env still looks like the placeholder value."
    echo "  The server will start, but the chat feature will not work until you"
    echo "  set a real API key in the .env file. See INSTRUCTION.md."
    echo
elif ! grep -Eq "^OPENAI_API_KEY=.+" ".env" 2>/dev/null; then
    echo
    echo "  NOTE: OPENAI_API_KEY appears to be empty in .env."
    echo "  The server will start, but the chat feature will not work until you"
    echo "  set a real API key in the .env file. See INSTRUCTION.md."
    echo
else
    echo "  API key appears to be configured."
fi
echo

# ---------------------------------------------------------------
# 7. Launch the application
# ---------------------------------------------------------------
echo "[7/7] Starting the Travel Agent server..."
echo
echo "  Once you see 'Application startup complete', open this in your browser:"
echo "  http://127.0.0.1:8000"
echo
echo "  Press CTRL+C in this window to stop the server."
echo "============================================================"
echo

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
STATUS=$?

if [ $STATUS -ne 0 ]; then
    echo
    echo "============================================================"
    echo "  The server stopped with an error (exit code $STATUS)."
    echo "  Scroll up to see details, or check INSTRUCTION.md's"
    echo "  'Troubleshooting' section for help."
    echo "============================================================"
    read -r -p "Press Enter to close this window..."
    exit 1
fi

read -r -p "Server stopped. Press Enter to close this window..."
