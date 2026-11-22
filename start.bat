@echo off
rem ============================================================
rem  Elderly Care System - start (backend + built frontend)
rem  Double-click this file, or run it from a terminal.
rem  Close this window to stop the server.
rem ============================================================
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] .venv not found in this folder.
  echo         Create it first: python -m venv .venv
  echo         Then: .venv\Scripts\pip install -r requirements.txt
  echo               .venv\Scripts\pip install -r system\backend\requirements.txt
  pause
  exit /b 1
)

if not exist "system\frontend\dist\index.html" (
  echo [WARN] frontend build not found, the page will show a JSON hint.
  echo        Build it: cd system\frontend ^&^& npm install ^&^& npm run build
  echo.
)

echo ============================================================
echo  Starting Elderly Care System
echo  URL  : http://127.0.0.1:8000
echo  Login: admin / 123456
echo  Stop : close this window
echo ============================================================

".venv\Scripts\python.exe" start.py

echo.
echo Server stopped.
pause
