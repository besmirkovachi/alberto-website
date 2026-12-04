@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Install Node.js LTS from https://nodejs.org and run this file again.
  pause
  exit /b 1
)
start "Alberto DE-EN Preview" cmd /k "set PORT=8095&& node server/index.cjs"
timeout /t 2 /nobreak >nul
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "http://127.0.0.1:8095"
) else (
  start "" "http://127.0.0.1:8095"
)
echo DE: http://127.0.0.1:8095/
echo EN: http://127.0.0.1:8095/en/
echo Close the server window when finished. Nothing is published.
endlocal
