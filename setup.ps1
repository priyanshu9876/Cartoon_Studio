$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
& .\check_system.ps1
python -c "import sys;assert (3,11)<=sys.version_info[:2]<=(3,13)"
if ($LASTEXITCODE) { throw 'Install Python 3.11 to 3.13 x64' }
python -m venv .venv
if ($LASTEXITCODE) { throw 'Virtual environment failed' }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Backend dependencies failed' }
& .\.venv\Scripts\python.exe -c "from dotenv import load_dotenv;load_dotenv();from media_tools import tool;tool('ffmpeg');tool('ffprobe')"
if ($LASTEXITCODE) { throw "Install FFmpeg and FFprobe or set FFMPEG_BIN in .env" }
if ((Get-Command npm.cmd -ErrorAction SilentlyContinue) -and (Get-Command node -ErrorAction SilentlyContinue)) {
 node -e "if(parseInt(process.versions.node)<22)process.exit(1)"
 if (!$LASTEXITCODE) {
 npm.cmd ci
 if (!$LASTEXITCODE) { npm.cmd run build }
 if ($LASTEXITCODE) { Write-Warning 'Frontend rebuild failed. Check Node 22.12+ and bundled dist.' }
 }
}
& .\.venv\Scripts\python.exe -c "import engine,fastapi,uvicorn,publishing;print(engine.rate)"
if ($LASTEXITCODE) { throw 'Backend check failed' }
Write-Host 'Ready. Run Start.bat. Configure a provider in .env for AI stories.'
