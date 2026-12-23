@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" call Setup.bat
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" "%~dp0run.py"
pause
