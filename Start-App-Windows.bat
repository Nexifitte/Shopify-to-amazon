@echo off
setlocal
REM --- Change into this script's folder ---
cd /d "%~dp0"

echo Checking Python...
python --version >nul 2>&1
IF ERRORLEVEL 1 (
  echo.
  echo ❌ Python is not installed or not on PATH.
  echo Download from https://www.python.org/downloads/windows/ and install.
  echo Be sure to tick "Add Python to PATH" during install.
  pause
  exit /b 1
)

echo Creating virtual environment (.venv) if missing...
if not exist ".venv" (
  python -m venv .venv
)

echo Activating virtual environment...
call .venv\Scripts\activate

echo Upgrading pip and installing requirements...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Starting app (a browser tab will open automatically)...
streamlit run app.py

echo.
echo If the browser didn't open, visit http://localhost:8501 in your browser.
pause
