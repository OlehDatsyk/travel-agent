@echo off
setlocal EnableDelayedExpansion
title Travel Agent - Startup
cd /d "%~dp0"

echo ========================================================
echo   Travel Agent - Starting Up (Was made by Oleh Datsyk)
echo ========================================================
echo.

REM ---------------------------------------------------------------
REM 1. Check Python is installed
REM ---------------------------------------------------------------
echo [1/7] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found on your system.
    echo Please install Python 3.12 or newer from https://www.python.org/downloads/
    echo IMPORTANT: During installation, check the box "Add Python to PATH".
    echo See INSTRUCTION.md for a full step-by-step guide.
    echo.
    pause
    exit /b 1
)
python --version
echo   Python found.
echo.

REM ---------------------------------------------------------------
REM 2. Create virtual environment if missing
REM ---------------------------------------------------------------
echo [2/7] Checking for virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    echo   No virtual environment found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo   Virtual environment created.
) else (
    echo   Virtual environment already exists.
)
echo.

REM ---------------------------------------------------------------
REM 3. Activate virtual environment
REM ---------------------------------------------------------------
echo [3/7] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo   Activated.
echo.

REM ---------------------------------------------------------------
REM 4. Install dependencies if missing
REM ---------------------------------------------------------------
echo [4/7] Checking dependencies...
python -c "import fastapi, uvicorn, openai, pydantic, httpx" >nul 2>nul
if errorlevel 1 (
    echo   Installing dependencies from requirements.txt ^(this may take a minute^)...
    pip install --upgrade pip >nul
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies. Check your internet connection.
        pause
        exit /b 1
    )
    echo   Dependencies installed.
) else (
    echo   Dependencies already installed.
)
echo.

REM ---------------------------------------------------------------
REM 5. Verify .env file exists
REM ---------------------------------------------------------------
echo [5/7] Checking for .env configuration file...
if not exist ".env" (
    echo   No .env file found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo ------------------------------------------------------------
    echo   ACTION NEEDED: Open the new ".env" file in VS Code and set
    echo   your OPENAI_API_KEY before using the chat feature.
    echo   See INSTRUCTION.md, section "Obtaining API keys".
    echo ------------------------------------------------------------
    echo.
) else (
    echo   .env file found.
)
echo.

REM ---------------------------------------------------------------
REM 6. Warn if the API key still looks unset
REM ---------------------------------------------------------------
echo [6/7] Checking API key configuration...
findstr /C:"OPENAI_API_KEY=sk-your-key-here" ".env" >nul 2>nul
if not errorlevel 1 (
    echo.
    echo   NOTE: OPENAI_API_KEY in .env still looks like the placeholder value.
    echo   The server will start, but the chat feature will not work until you
    echo   set a real API key in the .env file. See INSTRUCTION.md.
    echo.
) else (
    findstr /R /C:"^OPENAI_API_KEY=.+" ".env" >nul 2>nul
    if errorlevel 1 (
        echo.
        echo   NOTE: OPENAI_API_KEY appears to be empty in .env.
        echo   The server will start, but the chat feature will not work until you
        echo   set a real API key in the .env file. See INSTRUCTION.md.
        echo.
    ) else (
        echo   API key appears to be configured.
    )
)
echo.

REM ---------------------------------------------------------------
REM 7. Launch the application
REM ---------------------------------------------------------------
echo [7/7] Starting the Travel Agent server...
echo.
echo   Once you see "Application startup complete", open this in your browser:
echo   http://127.0.0.1:8000
echo.
echo   Press CTRL+C in this window to stop the server.
echo ============================================================
echo.

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

if errorlevel 1 (
    echo.
    echo ============================================================
    echo   The server stopped with an error. Scroll up to see details.
    echo   See INSTRUCTION.md section "Troubleshooting" for help.
    echo ============================================================
    pause
    exit /b 1
)

pause
