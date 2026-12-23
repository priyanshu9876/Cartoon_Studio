Set-Location $PSScriptRoot
foreach ($tool in 'python','node','npm.cmd','ffmpeg','nvidia-smi') {
 if (Get-Command $tool -ErrorAction SilentlyContinue) { Write-Host "$tool available" } else { Write-Warning "$tool missing" }
}
Get-CimInstance Win32_ComputerSystem | Select-Object NumberOfLogicalProcessors,TotalPhysicalMemory
Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM
