@echo off
cd /d "%~dp0"
call Stop.bat
if errorlevel 1 exit /b 1
call Start.bat
