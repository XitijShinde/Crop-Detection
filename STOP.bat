@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "STOPPED=0"

if exist ".kheticheck.pid" (
  set /p PID=<".kheticheck.pid"
  call :killpid
  del ".kheticheck.pid" >nul 2>&1
)

rem Fallback: whatever is listening on port 5000 from this project's Python
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /r /c:"127.0.0.1:5000 .*LISTENING"') do (
  set "PID=%%P"
  call :killpid
)

if "%STOPPED%"=="1" ( echo Kheti Check has been stopped. ) else ( echo Kheti Check was not running. )
timeout /t 3 >nul
exit /b 0

:killpid
if not defined PID goto :eof
tasklist /fi "PID eq %PID%" /fi "IMAGENAME eq python.exe" 2>nul | find /i "python.exe" >nul
if errorlevel 1 goto :eof
taskkill /PID %PID% /T /F >nul 2>&1 && set "STOPPED=1"
goto :eof
