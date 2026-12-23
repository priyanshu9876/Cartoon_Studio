@echo off
setlocal
cd /d "%~dp0"
python -c "import sys;sys.exit(0 if (3,11)<=sys.version_info[:2]<=(3,13) else 1)" || goto :python
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto :python
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :failed
".venv\Scripts\python.exe" -c "from dotenv import load_dotenv;load_dotenv();import engine,fastapi,uvicorn,publishing;from media_tools import tool;tool('ffmpeg');tool('ffprobe')" || goto :failed
if not exist "dist\index.html" goto :failed
echo Studio is ready. Run Start.bat.
exit /b 0
:python
echo Install Python 3.11 to 3.13 x64 with PATH enabled.
:failed
echo Check TROUBLESHOOTING.md for dependency and FFmpeg setup.
pause
exit /b 1
