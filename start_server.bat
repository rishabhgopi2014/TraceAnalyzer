@echo off
setlocal

echo ===================================================
echo    L2 FORENSIC ARCHITECT - STARTING SERVICES
echo ===================================================

:: 1. Check/Create Virtual Environment
if not exist ".venv" (
    echo [INFO] Creating Virtual Environment...
    python -m venv .venv
)

:: 2. Activate Virtual Environment
echo [INFO] Activating Environment...
call .venv\Scripts\activate.bat

:: 3. Install Dependencies
echo [INFO] Installing/Updating Requirements...
python -m pip install -r requirements.txt --quiet --disable-pip-version-check

:: 4. Start Flask Application
echo [SUCCESS] L2 Forensic Architect is launching...
echo [LINK] Dashboard: http://127.0.0.1:5000
python app.py

pause
endlocal
