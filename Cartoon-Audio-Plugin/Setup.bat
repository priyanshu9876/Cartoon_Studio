@echo off
cd /d "%~dp0"
set "PY=python"
if exist "..\.venv\Scripts\python.exe" set "PY=..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if "%PY%"=="python" (
  python -m venv .venv
  if errorlevel 1 exit /b 1
  set "PY=.venv\Scripts\python.exe"
)
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed.
  pause
  exit /b 1
)
where ffmpeg
where ffprobe
echo Setup finished. Double click Start-Audio.bat.
pause
