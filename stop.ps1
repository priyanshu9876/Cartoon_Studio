Set-Location $PSScriptRoot
if (Test-Path studio.pid) {
 $processId = [int](Get-Content studio.pid)
 $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$processId"
 if ($proc -and $proc.CommandLine -match 'run\.py' -and $proc.Name -eq 'python.exe' -and $proc.CommandLine.Contains($PSScriptRoot)) {
  Stop-Process -Id $processId -ErrorAction Stop
  Remove-Item -LiteralPath studio.pid -ErrorAction SilentlyContinue
 } elseif ($proc) { Write-Warning 'Cannot verify Studio process. Use Ctrl+C in its terminal.' }
}
