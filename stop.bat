@echo off
rem ============================================================
rem  Stop whatever is listening on port 8000 (the backend).
rem ============================================================
setlocal enabledelayedexpansion
set FOUND=0
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /C:":8000 " ^| findstr LISTENING') do (
  set FOUND=1
  echo Killing PID %%a on port 8000 ...
  taskkill /PID %%a /F >nul 2>&1
)
if "!FOUND!"=="0" (
  echo Nothing is listening on port 8000.
) else (
  echo Done.
)
pause
