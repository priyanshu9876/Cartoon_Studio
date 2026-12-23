@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -File ".\check_system.ps1"
pause
