@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Kheti Check
set "PORT=5000"
set "URL=http://127.0.0.1:%PORT%"

echo.
echo   =============================================
echo      Kheti Check - crop leaf disease detection
echo   =============================================
echo.

rem ---- 1. Python -----------------------------------------------------------
set "PY="
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>&1 && set "PY=python"
if not defined PY (
  py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>&1 && set "PY=py -3"
)
if not defined PY (
  echo [ERROR] Python 3.9 or newer was not found.
  echo         Install it from https://www.python.org/downloads/ and tick
  echo         "Add python.exe to PATH" during installation, then run START.bat again.
  goto :fail
)
echo [OK] Python found.

rem ---- 2. Virtual environment ---------------------------------------------
if not exist ".venv\Scripts\python.exe" (
  echo [..] Creating virtual environment in .venv ...
  %PY% -m venv .venv
  if errorlevel 1 ( echo [ERROR] Could not create the virtual environment. & goto :fail )
)
set "VPY=.venv\Scripts\python.exe"

rem ---- 3. Dependencies (only when missing or requirements.txt changed) ----
set "NEED_INSTALL=1"
if exist ".venv\requirements.installed" (
  fc /b "requirements.txt" ".venv\requirements.installed" >nul 2>&1 && set "NEED_INSTALL=0"
)
if "%NEED_INSTALL%"=="1" (
  echo [..] Installing dependencies. The first run can take several minutes...
  "%VPY%" -m pip install --upgrade pip >nul
  "%VPY%" -m pip install -r requirements.txt
  if errorlevel 1 ( echo [ERROR] Dependency installation failed. Check your internet connection. & goto :fail )
  copy /y "requirements.txt" ".venv\requirements.installed" >nul
)
echo [OK] Dependencies ready.

rem ---- 4. Trained model ----------------------------------------------------
for %%F in (best_model.pth class_names.json calibration.json domain_gate.pth domain_bank.pt) do (
  if not exist "models\%%F" (
    echo [ERROR] Trained model file models\%%F is missing.
    echo         See README.md, section "Retraining the model". The website does not retrain automatically.
    goto :fail
  )
)
echo [OK] Trained model found.

rem ---- 5. Already running? -------------------------------------------------
"%VPY%" -c "import urllib.request,sys; urllib.request.urlopen('%URL%/health', timeout=2); sys.exit(0)" >nul 2>&1
if not errorlevel 1 (
  echo [OK] Kheti Check is already running. Opening %URL%
  start "" "%URL%"
  goto :eof
)

rem ---- 6. Start the server (it opens the browser once it is ready) -----------

echo.
echo   Kheti Check is starting at %URL%
echo   Keep this window open while you use the website.
echo   To stop: close this window, press Ctrl+C, or run STOP.bat
echo.
"%VPY%" app.py --open-browser
goto :eof

:fail
echo.
pause
exit /b 1
