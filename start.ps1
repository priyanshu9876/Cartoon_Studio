$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv\Scripts\python.exe) -or !(Test-Path dist\index.html)) { & .\setup.ps1 }
Write-Host "Open the URL printed below. Press Ctrl+C to stop."
& .\.venv\Scripts\python.exe "$PSScriptRoot\run.py"
