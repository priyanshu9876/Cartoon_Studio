@echo off
setlocal
cd /d "%~dp0"
echo Optional Edge speech requires internet and sends dialogue to the online provider.
echo Verify service terms and voice output rights before use. No voice cloning is included.
set /p OK=Type YES to install edge-tts: 
if /I not "%OK%"=="YES" exit /b 0
if not exist .venv\Scripts\python.exe (echo Run Setup.bat first. & exit /b 1)
.venv\Scripts\python.exe -m pip install "edge-tts>=7,<8"
if errorlevel 1 (echo Installation failed. & pause & exit /b 1)
echo Restart Cartoon Studio before selecting edge-auto.
pause
