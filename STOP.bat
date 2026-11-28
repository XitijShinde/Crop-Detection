@echo off
setlocal
cd /d "%~dp0"
if not defined KHETI_PORT set "KHETI_PORT=5000"
echo Stopping Kheti Check (port %KHETI_PORT%) ...

rem Finds the server by its PID file (only if that process is really app.py) and by
rem whatever Python process is listening on the port, stops it, then verifies the port is free.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$port = %KHETI_PORT%; $ids = @();" ^
  "if (Test-Path '.kheticheck.pid') { $pf = [int]((Get-Content '.kheticheck.pid' -Raw).Trim());" ^
  "  $cim = Get-CimInstance Win32_Process -Filter \"ProcessId=$pf\" -ErrorAction SilentlyContinue;" ^
  "  if ($cim -and $cim.CommandLine -match 'app\.py') { $ids += $pf } }" ^
  "$ids += @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess);" ^
  "$n = 0; foreach ($id in ($ids | Where-Object { $_ } | Sort-Object -Unique)) {" ^
  "  $p = Get-Process -Id $id -ErrorAction SilentlyContinue;" ^
  "  if ($p -and $p.ProcessName -match '^(python|pythonw|py)$') { taskkill /PID $id /T /F | Out-Null; $n++ } }" ^
  "Remove-Item '.kheticheck.pid' -ErrorAction SilentlyContinue; Start-Sleep -Seconds 1;" ^
  "if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {" ^
  "  Write-Host 'Could not stop the program using port' $port '. Close the Kheti Check (START.bat) window or press Ctrl+C in it.'; exit 1 }" ^
  "elseif ($n -gt 0) { Write-Host 'Kheti Check has been stopped.' } else { Write-Host 'Kheti Check was not running.' }"

echo.
echo This window will close in 5 seconds...
timeout /t 5 >nul 2>&1
exit /b 0
